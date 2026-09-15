"""3.2 数字水印：把黑白水印藏进图片的最低有效位（LSB），再提取出来验证。

算法（幻灯片方法：取最低有效位）：
    1. 水印先用程序生成一张黑白图：白字 = 1、黑底 = 0，一个像素正好存 1 位；
    2. 把原图每个像素的最低有效位替换成水印的对应位（pixel & 0xFE | bit），
       像素值最多只变 1（例如 128 变成 129），肉眼完全看不出差别；
    3. 提取时只取出最低位再放大 255 倍：watermark = (pixel & 1) * 255，
       就能把当初藏进去的水印原样还原出来。
    载体必须保存成 BMP/PNG 等无损格式，JPEG 的有损压缩会把最低位冲掉。

用法：
    python code/watermarked_analyse.py                       # 弹窗选择操作：添加水印 / 提取水印 / 完整演示
    python code/watermarked_analyse.py extract images/图3.2-0.bmp   # 只从指定图片提取水印
"""
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageDraw, ImageFont


CV03_DIR = Path(__file__).resolve().parents[1]  # CV03 根目录
IMAGES_DIR = CV03_DIR / "images"                # 图片目录
WATERMARK_DIR = IMAGES_DIR / "watermark"        # 水印相关图片
COMB_PATH = WATERMARK_DIR / "图3.2-0.bmp"                     # 原始图片（水印载体）
WATERMARK_PATH = WATERMARK_DIR / "watermark_text.png"         # 生成的黑白水印图
WATERMARKED_PATH = WATERMARK_DIR / "图3.2-0_watermarked.bmp"  # 藏好水印的图片
EXTRACTED_PATH = WATERMARK_DIR / "图3.2-0_watermarked_bit0.png"  # 提取出的水印（固定名，覆盖上一次）
NOISE_PATH = WATERMARK_DIR / "图3.2-0_bit0.png"                  # 原图对照噪声（固定名，覆盖上一次）

WATERMARK_TEXT = "视觉感知"       # 水印内容
FALLBACK_TEXT = "CV 3.2 LSB"      # 找不到中文字体时改用的英文水印
FONT_CANDIDATES = (               # 依次尝试的系统字体
    "C:/Windows/Fonts/msyh.ttc",                          # Windows 微软雅黑
    "C:/Windows/Fonts/simhei.ttf",                        # Windows 黑体
    "/System/Library/Fonts/PingFang.ttc",                 # macOS 苹方
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",       # Linux 文泉驿正黑
)

IMAGE_FILETYPES = [("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff"), ("所有文件", "*.*")]


def ask_open_image(title):
    """弹出对话框选择一张图片；取消返回 None。"""
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(title=title, filetypes=IMAGE_FILETYPES, parent=root)
    root.destroy()
    return Path(path) if path else None


def notify_saved(message, title="处理完成"):
    """弹窗告知处理后的文件位置。"""
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo(title, message, parent=root)
    root.destroy()


def watermarked_output_path(cover_path):
    """按载体图片推导输出名：作业素材沿用固定名，其他图片保存在原目录、同名加后缀。"""
    cover_path = Path(cover_path)
    if cover_path == COMB_PATH:
        return WATERMARKED_PATH
    return cover_path.with_name(cover_path.stem + "_watermarked.bmp")


def bit0_output_path(image_path):
    """按输入图片推导取最低位结果的输出名：作业素材沿用固定名，其他同名加后缀。"""
    image_path = Path(image_path)
    if image_path == WATERMARKED_PATH:
        return EXTRACTED_PATH
    if image_path == COMB_PATH:
        return NOISE_PATH
    return image_path.with_name(image_path.stem + "_bit0.png")


def load_font(size):
    """优先加载系统中文字体，找不到就退回 Pillow 自带字体（只能显示英文）。"""
    for font_path in FONT_CANDIDATES:
        if Path(font_path).exists():
            return ImageFont.truetype(font_path, size), True
    try:
        return ImageFont.load_default(size), False
    except TypeError:  # 旧版 Pillow 不支持指定字号
        return ImageFont.load_default(), False


def make_watermark(size, text=WATERMARK_TEXT):
    """生成黑白水印图：黑底白字，白色记为 1、黑色记为 0。"""
    width, height = size
    font, supports_chinese = load_font(max(12, int(height * 0.22)))
    if not supports_chinese and not text.isascii():
        text = FALLBACK_TEXT  # 系统没有中文字体，换英文水印，避免画出乱码方块


    canvas = Image.new("L", (width, height), 0)  # 黑底
    ImageDraw.Draw(canvas).multiline_text(
        (width / 2, height / 2), text, fill=255, font=font,
        anchor="mm", align="center", spacing=height * 0.08,
    )

    watermark = np.array(canvas)
    print("水印内容：", text.replace("\n", " / "),
          "  白色像素数（= 要藏的位数）：", int((watermark > 127).sum()))
    return watermark


def psnr(original, watermarked):
    """峰值信噪比：衡量藏水印前后的画面差别，一般大于 40 dB 就看不出差别。"""
    diff = original.astype(np.float64) - watermarked.astype(np.float64)
    mse = float((diff ** 2).mean())
    return float("inf") if mse == 0 else float(10 * np.log10(255.0 ** 2 / mse))


def embed_watermark(cover_path=None, watermark=None, output_path=None, notify=True):
    """添加水印：把水印写进图片每个通道的最低有效位，保存成无损 BMP。

    cover_path 不给时弹出对话框选择载体图片；watermark 不给时询问是从文件
    选择还是自动生成；output_path 不给时按载体图片自动命名（同名覆盖）。
    完成后弹窗告知结果文件位置（notify=False 时不弹）。取消选择返回 None。
    """
    if cover_path is None:
        cover_path = ask_open_image("请选择要添加水印的图片（载体）")
        if cover_path is None:
            print("没有选择载体图片，程序结束。")
            return None
    cover_path = Path(cover_path)
    cover = np.array(Image.open(cover_path).convert("RGB"), dtype=np.uint8)
    height, width = cover.shape[:2]

    print("-" * 64)
    print("载体图片：", cover_path.name, "  尺寸：%d x %d（宽 x 高）" % (width, height))
    print("可藏水印位数：", height * width, "（每像素 1 位，与通道数无关）")

    if watermark is None:
        root = tk.Tk()
        root.withdraw()
        use_file = messagebox.askyesnocancel(
            "水印来源",
            "是否从文件选择水印图片？\n\n是 —— 选择一张图片作为水印\n否 —— 自动生成黑白文字水印",
            parent=root,
        )
        root.destroy()
        if use_file is None:
            print("取消添加水印，程序结束。")
            return None
        if use_file:
            watermark = ask_open_image("请选择水印图片")
            if watermark is None:
                print("没有选择水印图片，程序结束。")
                return None

    if watermark is None:
        watermark = make_watermark((width, height))
    elif not isinstance(watermark, np.ndarray):  # 传进来的是水印图片路径
        watermark = np.array(
            Image.open(watermark).convert("L").resize((width, height), Image.Resampling.NEAREST)
        )
    else:
        watermark = np.asarray(watermark)
    if watermark.shape[:2] != (height, width):
        raise ValueError("水印尺寸必须和载体图片一致，请先缩放水印。")

    if output_path is None:
        output_path = watermarked_output_path(cover_path)
    output_path = Path(output_path)

    bits = (watermark > 127).astype(np.uint8)  # 白 = 1、黑 = 0
    # & 0xFE 把最低位清零，| bits 再把水印位写进去；RGB 三个通道都写同一位，
    # 提取时任取一个通道都能还原，画面改动也仍然是最小（每个通道最多差 1）。
    watermarked = (cover & 0xFE) | bits[:, :, None]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(watermarked).save(output_path)  # BMP 无损，最低位不会被破坏
    print("含水印图片已保存：", output_path.name)
    print("藏水印前后 PSNR：%.2f dB（越高越看不出差别）" % psnr(cover, watermarked))
    if notify:
        notify_saved("含水印图片已保存到：\n" + str(output_path.resolve()), "添加水印完成")
    return watermarked


def extract_watermark(image_path: Path | str | None = None,
                      output_path: Path | str | None = None, notify=True):
    """提取水印：取出每个像素的最低 1 位并放大成黑白水印图。

    image_path 不给时弹出对话框选择图片；output_path 不给时按输入图片自动命名
    （作业素材用固定名，重复运行覆盖上一次，不堆积文件）。
    完成后弹窗告知结果文件位置（notify=False 时不弹）。
    """
    if image_path is None:
        image_path = ask_open_image("请选择要提取水印的图片")
        if image_path is None:
            print("没有选择图片，程序结束。")
            return None
    image_path = Path(image_path)
    if output_path is None:
        output_path = bit0_output_path(image_path)
    output_path = Path(output_path)

    image = np.array(Image.open(image_path).convert("RGB"))
    print("待处理图片：", image_path.name)
    print("图片尺寸：", image.shape[1], "x", image.shape[0], "  通道数：", image.shape[2])

    watermark = ((image & 1) * 255).astype(np.uint8)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(watermark).save(output_path)  # 同名直接覆盖

    print("水印图已保存：", output_path.name)
    print("白色像素数：", int((watermark != 0).sum()))
    if notify:
        notify_saved("提取的水印图已保存到：\n" + str(output_path.resolve()), "提取水印完成")
    return watermark


def run(image_path=None, notify=True):
    """完整演示：选择图片 -> 生成水印 -> 藏进图片 -> 再提取出来做比对。"""
    if image_path is None:
        image_path = ask_open_image("请选择载体图片（将自动生成文字水印并藏入）")
        if image_path is None:
            print("没有选择图片，程序结束。")
            return None, None
    image_path = Path(image_path)
    cover_size = Image.open(image_path).size
    watermarked_path = watermarked_output_path(image_path)

    print("=" * 64)
    print("第 1 步：生成黑白水印")
    watermark = make_watermark(cover_size)
    Image.fromarray(watermark).save(WATERMARK_PATH)
    print("水印图已保存：", WATERMARK_PATH.name)

    print("=" * 64)
    print("第 2 步：添加水印（写入最低有效位）")
    embed_watermark(image_path, watermark, watermarked_path, notify=False)

    print("=" * 64)
    print("第 3 步：从含水印图片中提取水印")
    extracted_path = bit0_output_path(watermarked_path)
    extracted = extract_watermark(watermarked_path, extracted_path, notify=False)
    same = extracted is not None and bool(
        np.all((extracted > 127) == (watermark > 127)[:, :, None]))
    print("提取结果与原始水印是否完全一致：", same)

    print("=" * 64)
    print("对照：原图本来没藏水印，对它取最低位只能得到噪声")
    extract_watermark(image_path, bit0_output_path(image_path), notify=False)

    if notify:
        notify_saved(
            "处理完成，生成的文件：\n\n"
            "1. 水印图：\n" + str(WATERMARK_PATH.resolve()) + "\n\n"
            "2. 含水印图片：\n" + str(watermarked_path.resolve()) + "\n\n"
            "3. 提取出的水印：\n" + str(extracted_path.resolve()) + "\n\n"
            "4. 原图对照噪声：\n" + str(bit0_output_path(image_path).resolve()),
            "数字水印完整演示完成")
    return watermark, extracted


def choose_action():
    """启动时弹窗选择要执行的操作；关闭窗口返回 None。"""
    choice = {"action": None}

    window = tk.Tk()
    window.title("数字水印工具（LSB 最低有效位）")
    window.resizable(False, False)
    tk.Label(window, text="请选择要执行的操作：",
             font=("Microsoft YaHei", 11, "bold")).pack(padx=20, pady=(14, 8))

    def pick(action):
        choice["action"] = action
        window.destroy()

    actions = (
        ("1. 添加水印（可选择水印图片，也可自动生成）", "embed"),
        ("2. 提取水印（从图片中还原水印）", "extract"),
        ("3. 完整演示（自动生成水印 → 藏入 → 提取验证）", "run"),
    )
    for text, action in actions:
        tk.Button(window, text=text, width=44, anchor="center",
                  font=("Microsoft YaHei", 10), relief="groove",
                  command=lambda a=action: pick(a)).pack(padx=20, pady=4)

    tk.Label(window, text="直接关闭窗口 = 退出程序", fg="#888888").pack(pady=(6, 10))

    window.update_idletasks()  # 窗口居中显示
    width, height = window.winfo_width(), window.winfo_height()
    window.geometry("+%d+%d" % ((window.winfo_screenwidth() - width) // 2,
                                 (window.winfo_screenheight() - height) // 2))
    window.mainloop()
    return choice["action"]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "extract":  # 兼容命令行用法
        extract_watermark(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        action = choose_action()
        if action == "embed":
            embed_watermark()
        elif action == "extract":
            extract_watermark()
        elif action == "run":
            run()
        else:
            print("没有选择操作，程序结束。")
