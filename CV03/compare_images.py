"""3.2 提取 comb 图片中隐藏的水印（幻灯片方法：取最低有效位）。"""
from pathlib import Path

import numpy as np
from PIL import Image


CV03_DIR = Path(__file__).resolve().parent
COMB_PATH = CV03_DIR / "comb_15.bmp"


def extract_watermark(comb_path=COMB_PATH):
    """读取 comb 图，取出每个像素的最低 1 位并放大成黑白水印图。"""
    comb = np.array(Image.open(comb_path).convert("RGB"))
    print("待处理图片：", comb_path.name)
    print("图片尺寸：", comb.shape[1], "x", comb.shape[0], "  通道数：", comb.shape[2])

    watermark = ((comb & 1) * 255).astype(np.uint8)
    output_path = CV03_DIR / f"{comb_path.stem}_bit0.png"
    Image.fromarray(watermark).save(output_path)

    print("水印图已保存：", output_path.name)
    print("白色像素数：", int((watermark != 0).sum()))
    return watermark


if __name__ == "__main__":
    extract_watermark()
