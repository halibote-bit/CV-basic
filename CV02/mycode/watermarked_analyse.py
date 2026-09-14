"""3.2 数字水印：把黑白水印藏进图片的最低有效位（LSB），再提取出来验证。

算法（幻灯片方法：取最低有效位）：
    1. 水印先用程序生成一张黑白图：白字 = 1、黑底 = 0，一个像素正好存 1 位；
    2. 把原图每个像素的最低有效位替换成水印的对应位（pixel & 0xFE | bit），
       像素值最多只变 1（例如 128 变成 129），肉眼完全看不出差别；
    3. 提取时只取出最低位再放大 255 倍：watermark = (pixel & 1) * 255，
       就能把当初藏进去的水印原样还原出来。
    载体必须保存成 BMP/PNG 等无损格式，JPEG 的有损压缩会把最低位冲掉。

用法：
    python code/watermarked_analyse.py                       # 生成水印 -> 藏水印 -> 提取验证
    python code/watermarked_analyse.py extract images/图3.2-0.bmp   # 只从指定图片提取水印
"""
from pathlib import Path
import sys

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


def embed_watermark(cover_path=COMB_PATH, watermark=None, output_path=WATERMARKED_PATH):
    """添加水印：把水印写进图片每个通道的最低有效位，保存成无损 BMP。

    watermark 可以是灰度数组，也可以是水印图片路径；不给就按载体尺寸自动生成。
    """
    cover_path = Path(cover_path)
    cover = np.array(Image.open(cover_path).convert("RGB"), dtype=np.uint8)
    height, width = cover.shape[:2]

    print("-" * 64)
    print("载体图片：", cover_path.name, "  尺寸：%d x %d（宽 x 高）" % (width, height))
    print("可藏水印位数：", height * width, "（每像素 1 位，与通道数无关）")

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

    bits = (watermark > 127).astype(np.uint8)  # 白 = 1、黑 = 0
    # & 0xFE 把最低位清零，| bits 再把水印位写进去；RGB 三个通道都写同一位，
    # 提取时任取一个通道都能还原，画面改动也仍然是最小（每个通道最多差 1）。
    watermarked = (cover & 0xFE) | bits[:, :, None]

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(watermarked).save(output_path)  # BMP 无损，最低位不会被破坏
    print("含水印图片已保存：", Path(output_path).name)
    print("藏水印前后 PSNR：%.2f dB（越高越看不出差别）" % psnr(cover, watermarked))
    return watermarked


def extract_watermark(image_path: Path | str = COMB_PATH, output_path: Path | str | None = None):
    """提取水印：取出每个像素的最低 1 位并放大成黑白水印图。

    输出文件名固定（默认为 EXTRACTED_PATH），重复运行只会覆盖上一次生成的文件，
    不会因为输入图片不同而在目录里堆积一堆 *_bit0.png。
    """
    image_path = Path(image_path)
    output_path = Path(output_path) if output_path is not None else EXTRACTED_PATH
    image = np.array(Image.open(image_path).convert("RGB"))
    print("待处理图片：", image_path.name)
    print("图片尺寸：", image.shape[1], "x", image.shape[0], "  通道数：", image.shape[2])

    watermark = ((image & 1) * 255).astype(np.uint8)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(watermark).save(output_path)  # 同名直接覆盖

    print("水印图已保存：", output_path.name)
    print("白色像素数：", int((watermark != 0).sum()))
    return watermark


def run():
    """完整演示：生成水印 -> 藏进图片 -> 再提取出来做比对。"""
    cover_size = Image.open(COMB_PATH).size

    print("=" * 64)
    print("第 1 步：生成黑白水印")
    watermark = make_watermark(cover_size)
    Image.fromarray(watermark).save(WATERMARK_PATH)
    print("水印图已保存：", WATERMARK_PATH.name)

    print("=" * 64)
    print("第 2 步：添加水印（写入最低有效位）")
    embed_watermark(COMB_PATH, watermark, WATERMARKED_PATH)

    print("=" * 64)
    print("第 3 步：从含水印图片中提取水印")
    extracted = extract_watermark(WATERMARKED_PATH, EXTRACTED_PATH)
    same = bool(np.all((extracted > 127) == (watermark > 127)[:, :, None]))
    print("提取结果与原始水印是否完全一致：", same)

    print("=" * 64)
    print("对照：原图本来没藏水印，对它取最低位只能得到噪声")
    extract_watermark(COMB_PATH, NOISE_PATH)
    return watermark, extracted


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "extract":
        extract_watermark(sys.argv[2] if len(sys.argv) > 2 else COMB_PATH)
    else:
        run()
