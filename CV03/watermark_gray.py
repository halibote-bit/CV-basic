"""3.3 在灰度图中嵌入黑白数字水印。

水印使用文字生成黑白图，再把水印的黑白值写入载体图像最低位。
姓名和学号可直接修改 WATERMARK_TEXT。
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


CV03_DIR = Path(__file__).resolve().parent
IMAGE_PATH = CV03_DIR.parent / "test.jpg"
OUTPUT_PATH = CV03_DIR / "gray_watermarked.bmp"
EXTRACTED_PATH = CV03_DIR / "gray_watermark_extracted.bmp"
WATERMARK_TEXT = "Name 20240001"


def get_font(size=32):
    for path in (
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def create_watermark(size, text=WATERMARK_TEXT):
    watermark = Image.new("L", size, 0)
    draw = ImageDraw.Draw(watermark)
    draw.text((10, 10), text, fill=255, font=get_font(max(12, size[1] // 12)))
    return watermark


def embed_watermark(gray_image, watermark):
    gray = np.array(gray_image.convert("L"))
    watermark = watermark.resize(gray_image.size, Image.Resampling.NEAREST)
    watermark_bits = np.array(watermark) > 0
    result = (gray & 254) | watermark_bits.astype(np.uint8)
    return Image.fromarray(result)


def extract_watermark(watermarked):
    values = np.array(watermarked.convert("L")) & 1
    return Image.fromarray((values * 255).astype(np.uint8))


def run(image_path=IMAGE_PATH):
    original = Image.open(image_path).convert("L")
    watermark = create_watermark(original.size)
    watermarked = embed_watermark(original, watermark)
    extracted = extract_watermark(watermarked)

    watermarked.save(OUTPUT_PATH)
    extracted.save(EXTRACTED_PATH)
    print("灰度数字水印已保存：", OUTPUT_PATH)
    print("提取的水印已保存：", EXTRACTED_PATH)


if __name__ == "__main__":
    run()
