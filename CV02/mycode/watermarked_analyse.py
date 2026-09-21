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
WATERMARKED_SUBDIR = WATERMARK_DIR / "watermarked"  # 含水印的载体图（嵌入产物）
EXTRACTED_SUBDIR = WATERMARK_DIR / "extracted"      # 提取出的水印图
SHARED_DIR = IMAGES_DIR / "shared"              # 原始图片（统一从这里取）
COMB_PATH = SHARED_DIR / "test.jpg"                     # 默认原图（水印载体，统一来自 shared）
WATERMARK_PATH = WATERMARK_DIR / "watermark_text.png"         # 生成的黑白水印图
WATERMARKED_PATH = WATERMARKED_SUBDIR / "test_watermarked.bmp"  # 藏好水印的图片（落到子目录）
EXTRACTED_PATH = EXTRACTED_SUBDIR / "test_watermarked_bit0.png"  # 提取出的水印（固定名，覆盖上一次）
NOISE_PATH = EXTRACTED_SUBDIR / "test_bit0.png"                  # 原图对照噪声（固定名，覆盖上一次）
WATERMARKED_SUBDIR.mkdir(parents=True, exist_ok=True)
EXTRACTED_SUBDIR.mkdir(parents=True, exist_ok=True)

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
    """按载体图片推导输出名：作业素材沿用固定名，其他图片统一保存在 watermarked 子目录。"""
    cover_path = Path(cover_path)
    if cover_path == COMB_PATH:
        return WATERMARKED_PATH
    return WATERMARKED_SUBDIR / (cover_path.stem + "_watermarked.bmp")


def bit0_output_path(image_path):
    """按输入图片推导取最低位结果的输出名：统一落到 extracted 子目录。"""
    image_path = Path(image_path)
    if image_path == WATERMARKED_PATH:
        return EXTRACTED_PATH
    if image_path == COMB_PATH:
        return NOISE_PATH
    return EXTRACTED_SUBDIR / (image_path.stem + "_bit0.png")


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


def embed_watermark_at_level(cover_path, level=0, watermark=None, output_path=None, notify=False):
    """把水印藏进载体的第 level 位（0=第一层=最低位，1=第二层，2=第三层……）。

    原 embed_watermark 固定写在 bit0；本函数是它的"任意位层"版本，
    但完全独立、不调用原函数，所以原函数逻辑保持不变。
    if level == 0: 行为与原 embed_watermark 一致（(cover & 0xFE) | bits）。
    if level >= 1: 把第 level 位清零再写水印：(cover & mask) | (bits << level)，
                   其中 mask = 0xFF & ~(1 << level)，例如 level=1 时 mask=0xFD。
    """
    cover_path = Path(cover_path)
    cover = np.array(Image.open(cover_path).convert("RGB"), dtype=np.uint8)
    height, width = cover.shape[:2]

    # 水印：先按高度/宽度做成与载体同尺寸的二值图
    if watermark is None:
        watermark = make_watermark((width, height))
    elif not isinstance(watermark, np.ndarray):
        watermark = np.array(
            Image.open(watermark).convert("L").resize((width, height), Image.Resampling.NEAREST)
        )
    else:
        watermark = np.asarray(watermark)
    if watermark.shape[:2] != (height, width):
        raise ValueError("水印尺寸必须和载体图片一致，请先缩放水印。")

    bits = (watermark > 127).astype(np.uint8)                  # 白=1、黑=0
    mask = np.uint8(0xFF & ~(1 << level))                      # 把第 level 位清零，其他位保留
    watermarked = (cover & mask) | (bits << level)[:, :, None]  # 水印位抬到第 level 位再写入

    if output_path is None:
        output_path = WATERMARKED_SUBDIR / (cover_path.stem + f"_watermarked_lv{level}.bmp")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(watermarked).save(output_path)             # BMP 无损，位平面不被破坏

    print("-" * 64)
    print(f"层位：bit{level}（第 {level + 1} 层）  载体：", cover_path.name,
          "  尺寸：%d x %d" % (width, height))
    print("含水印图片已保存：", output_path.name)
    print("藏水印前后 PSNR：%.2f dB（越高越看不出差别）" % psnr(cover, watermarked))
    if notify:
        notify_saved("含水印图片已保存到：\n" + str(output_path.resolve()),
                     f"添加水印（第 {level + 1} 层）完成")
    return watermarked, output_path


def extract_watermark_at_level(image_path, level=0, output_path=None, notify=False):
    """从含水印图中取出第 level 位并放大成黑白水印图。与 extract_watermark 平行、不调用它。"""
    image_path = Path(image_path)
    image = np.array(Image.open(image_path).convert("RGB"))

    watermark = ((image >> level) & 1) * 255            # 把第 level 位右移到最低位，再放大
    watermark = watermark.astype(np.uint8)

    if output_path is None:
        output_path = EXTRACTED_SUBDIR / (image_path.stem + f"_bit{level}.png")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(watermark).save(output_path)

    print(f"层位：bit{level}（第 {level + 1} 层）  待处理图片：", image_path.name)
    print("水印图已保存：", output_path.name)
    print("白色像素数：", int((watermark != 0).sum()))
    if notify:
        notify_saved("提取的水印图已保存到：\n" + str(output_path.resolve()),
                     f"提取水印（第 {level + 1} 层）完成")
    return watermark, output_path


def embed_watermark_multi_levels(cover_path, levels=(1, 2), watermark=None, output_path=None, notify=False):
    """把同一份水印同时藏进多个位平面（默认 bit1 + bit2）。原函数逻辑不动，独立新增。"""
    cover_path = Path(cover_path)
    cover = np.array(Image.open(cover_path).convert("RGB"), dtype=np.uint8)
    height, width = cover.shape[:2]

    if watermark is None:
        watermark = make_watermark((width, height))
    elif not isinstance(watermark, np.ndarray):
        watermark = np.array(
            Image.open(watermark).convert("L").resize((width, height), Image.Resampling.NEAREST)
        )
    else:
        watermark = np.asarray(watermark)
    if watermark.shape[:2] != (height, width):
        raise ValueError("水印尺寸必须和载体图片一致，请先缩放水印。")

    bits = (watermark > 127).astype(np.uint8)
    watermarked = cover.copy()
    for level in levels:
        mask = np.uint8(0xFF & ~(1 << level))
        watermarked = (watermarked & mask) | (bits << level)[:, :, None]

    if output_path is None:
        output_path = WATERMARKED_SUBDIR / (cover_path.stem + "_watermarked_multi.bmp")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(watermarked).save(output_path)

    print("-" * 64)
    print(f"合并层位：{[f'bit{lv}' for lv in levels]}   载体：", cover_path.name,
          "  尺寸：%d x %d" % (width, height))
    print("含水印图片已保存：", output_path.name)
    print("藏水印前后 PSNR：%.2f dB（越高越看不出差别）" % psnr(cover, watermarked))
    if notify:
        notify_saved("含水印图片已保存到：\n" + str(output_path.resolve()),
                     "添加水印（多层级合并）完成")
    return watermarked, output_path


def extract_watermark_multi_levels(image_path, levels=(1, 2), output_dir=None, notify=False):
    """从含水印图中分别提取多个位平面（默认 bit1 + bit2）。原函数逻辑不动，独立新增。"""
    image_path = Path(image_path)
    image = np.array(Image.open(image_path).convert("RGB"))
    if output_dir is None:
        output_dir = EXTRACTED_SUBDIR
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for level in levels:
        watermark = ((image >> level) & 1) * 255
        watermark = watermark.astype(np.uint8)
        out_path = output_dir / (image_path.stem + f"_bit{level}.png")
        Image.fromarray(watermark).save(out_path)
        results.append((level, out_path))
        print(f"层位：bit{level}（第 {level + 1} 层）  已提取 -> ", out_path.name)

    if notify:
        notify_saved("提取的水印图已保存到：\n" + str(output_dir.resolve()),
                     "提取水印（多层级）完成")
    return results


def run_multi_levels(cover_path=None, levels=(1, 2), notify=False):
    """跑一遍：合并藏入 bit1+bit2 -> 分别提取 bit1、bit2。"""
    if cover_path is None:
        cover_path = COMB_PATH
    cover_path = Path(cover_path)
    watermarked_path = WATERMARKED_SUBDIR / (cover_path.stem + "_watermarked_multi.bmp")
    embed_watermark_multi_levels(cover_path, levels=levels, output_path=watermarked_path, notify=False)
    extract_watermark_multi_levels(watermarked_path, levels=levels, notify=False)


def run_two_levels(cover_path, levels=(0, 1), extract_each=True, notify=False, output_dir=None):
    """选一张原图，分别在第 1 层（bit0）、第 2 层（bit1）……添加水印并提取验证。

    返回：(cover_path, [(level, watermarked_path, extracted_path), ...])
    """
    cover_path = Path(cover_path)
    if output_dir is None:
        output_dir = WATERMARK_DIR  # 默认输出到 watermark 目录，不污染 shared
    print("=" * 64)
    print("载体原图：", cover_path.resolve())
    print("=" * 64)
    results = []
    for level in levels:
        out_path = Path(output_dir) / (cover_path.stem + f"_watermarked_lv{level}.bmp")
        watermarked, w_out = embed_watermark_at_level(cover_path, level=level,
                                                       output_path=out_path, notify=False)
        extracted_path = None
        if extract_each:
            _, e_out = extract_watermark_at_level(w_out, level=level, notify=False)
            extracted_path = e_out
        results.append((level, w_out, extracted_path))
    print("=" * 64)
    print("全部完成：")
    for level, w_out, e_out in results:
        print(f"  第 {level + 1} 层 (bit{level}) -> 含水印图: {w_out}")
        if e_out is not None:
            print(f"                     提取的水印: {e_out}")
    return cover_path, results


def run_layered_from_lv1(lv1_path, levels=(1, 2), verify_others=True, notify=False):
    """在「已有第 1 层水印图」上分别叠加第 2 层、第 3 层水印（其余层保持不变）。

    做法：直接调用 embed_watermark_at_level(... level=k)，它只动第 k 位，
    所以其它位（特别是第 1 层 bit0）原封不动。
    verify_others=True 时会比对每一步前后图像在「非目标层」的位面是否完全一致，
    给出"其余层不变"的硬证据（应该 100% 相同）。

    返回：(lv1_path, [(level, watermarked_path, verify_report), ...])
    """
    lv1_path = Path(lv1_path)
    cover_path = lv1_path
    print("=" * 64)
    print("起点（第 1 层含水印图）:", cover_path.resolve())
    print("=" * 64)

    # 计算输出后缀：lan1 = 第1层之上叠第2层；lan2 = 之上再叠第3层
    # 如果起点已经带 _lv0（只有 bit0）这种后缀，先去掉，避免输出名变长
    stem = cover_path.stem
    for tail in ("_lv0", "_lv1", "_lv2", "_lv3", "_lan1", "_lan2", "_lan3"):
        if stem.endswith(tail):
            stem = stem[:-len(tail)]
            break
    out_suffixes = {1: "_lan1", 2: "_lan2", 3: "_lan3", 4: "_lan4"}

    results = []
    for level in levels:
        before = np.array(Image.open(cover_path).convert("RGB"), dtype=np.uint8)
        # 手动指定输出文件名，避开 embed_watermark_at_level 的默认 _lv{k}.bmp 命名
        custom_out = cover_path.with_name(stem + out_suffixes.get(level, f"_lan{level}") + ".bmp")
        watermarked, w_out = embed_watermark_at_level(cover_path, level=level,
                                                       output_path=custom_out, notify=False)

        report = ""
        if verify_others:
            after = np.array(Image.open(w_out).convert("RGB"), dtype=np.uint8)
            print(f"--- 校验「第 {level + 1} 层写入后，其余层是否不变 ---")
            report_lines = []
            for other in range(8):
                if other == level:
                    continue                       # 跳过本次写入的层
                other_mask = 1 << other
                same = bool(np.array_equal(before & other_mask, after & other_mask))
                status = "[OK] 完全一致" if same else "[CHANGED] 有变化"
                line = f"  bit{other}（第 {other + 1} 层）: {status}"
                print(line)
                report_lines.append(line)
            report = "\n".join(report_lines)
            print(f"  bit{level}（第 {level + 1} 层，本次写入）: 已嵌入水印（按设计变化）")

        results.append((level, w_out, report))
        cover_path = w_out                            # 下一层的载体 = 本次输出

    print("=" * 64)
    print("全部完成：")
    for level, w_out, _ in results:
        print(f"  第 {level + 1} 层 (bit{level}) -> 含水印图: {w_out}")
    return lv1_path, results


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "extract":  # 兼容命令行用法
        extract_watermark(sys.argv[2] if len(sys.argv) > 2 else None)
    elif len(sys.argv) > 1 and sys.argv[1] == "two-levels":  # 新增：跑两层水印
        cover = sys.argv[2] if len(sys.argv) > 2 else COMB_PATH
        run_two_levels(cover)
    elif len(sys.argv) > 1 and sys.argv[1] == "multi-levels":  # 新增：倒数第2位、第3位合并藏水印 + 提取
        cover = sys.argv[2] if len(sys.argv) > 2 else COMB_PATH
        run_multi_levels(cover, levels=(1, 2))
    elif len(sys.argv) > 1 and sys.argv[1] == "layered-add":  # 新增：基于已有第 1 层叠加第 2、3 层
        # 默认在 watermarked 子目录里找 test_watermarked_lv0.bmp 作为第 1 层起点
        candidates = [str(p) for p in WATERMARKED_SUBDIR.iterdir()
                      if p.name.endswith("test_watermarked_lv0.bmp") and p.suffix == ".bmp"]
        if not candidates:
            print("在", WATERMARKED_SUBDIR, "下找不到 test_watermarked_lv0.bmp（已含第 1 层水印图），请确认第一层水印图存在。")
            sys.exit(1)
        run_layered_from_lv1(candidates[0], levels=(1, 2))
    else:
        # 无参数默认：一次跑完所有产物（不弹窗）
        # 1) 在 test.jpg 上加第 1 层（bit0）水印
        embed_watermark(COMB_PATH, None, WATERMARKED_PATH, notify=False)
        # 2) 提取水印做验证
        extract_watermark(WATERMARKED_PATH, EXTRACTED_PATH, notify=False)
        # 3) 在 test.jpg 上分别跑 level=0 和 level=1 各一遍（_lv0.bmp、_lv1.bmp）
        run_two_levels(COMB_PATH, levels=(0, 1), extract_each=False, notify=False)
        # 4) 在第 1 层（_lv0.bmp）之上叠加第 2、3 层 -> _lan1.bmp、_lan2.bmp
        lv0 = WATERMARKED_SUBDIR / "test_watermarked_lv0.bmp"
        if lv0.exists():
            run_layered_from_lv1(lv0, levels=(1, 2), verify_others=False, notify=False)
