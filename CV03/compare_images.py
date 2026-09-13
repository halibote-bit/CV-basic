"""3.2 比较 comb 图片和图3.2-0。

比较内容包括图片尺寸、通道数和像素平均绝对差。
comb_15.bmp 可以替换为 comb_1.bmp 到 comb_15.bmp 中的任意一张。
"""
from pathlib import Path

import numpy as np
from PIL import Image


CV03_DIR = Path(__file__).resolve().parent
REFERENCE_PATH = CV03_DIR / "图3.2-0.bmp"
COMB_PATH = CV03_DIR / "comb_15.bmp"


def read_rgb(path):
    return np.array(Image.open(path).convert("RGB"))


def compare_images(comb_path=COMB_PATH, reference_path=REFERENCE_PATH):
    comb = read_rgb(comb_path)
    reference = read_rgb(reference_path)

    print("待比较图片：", comb_path.name)
    print("参考图片：", reference_path.name)
    print("待比较图片尺寸：", comb.shape[1], "x", comb.shape[0])
    print("参考图片尺寸：", reference.shape[1], "x", reference.shape[0])
    print("通道数：", comb.shape[2], "和", reference.shape[2])

    if comb.shape != reference.shape:
        print("两张图片尺寸不同，先将待比较图片缩放到参考图片大小。")
        comb = np.array(
            Image.fromarray(comb).resize(
                (reference.shape[1], reference.shape[0]), Image.Resampling.NEAREST
            )
        )

    difference = np.abs(comb.astype(np.int16) - reference.astype(np.int16))
    mean_difference = difference.mean()
    different_pixels = np.any(difference != 0, axis=2).sum()
    total_pixels = reference.shape[0] * reference.shape[1]

    print("平均绝对像素差：", round(float(mean_difference), 2))
    print("不同像素数量：", int(different_pixels), "/", total_pixels)
    print("不同像素比例：", round(float(different_pixels / total_pixels * 100), 2), "%")
    return difference


if __name__ == "__main__":
    compare_images()
