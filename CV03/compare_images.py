"""3.2 使用异或比较两张图片并生成解密图。

如果 comb 图片是由原图和图3.2-0.bmp 进行 XOR 得到的，
再次执行 comb XOR 图3.2-0.bmp，就可以恢复出原图。
"""
from pathlib import Path

import numpy as np
from PIL import Image


CV03_DIR = Path(__file__).resolve().parent
REFERENCE_PATH = CV03_DIR / "图3.2-0.bmp"
COMB_PATH = CV03_DIR / "comb_15.bmp"
OUTPUT_PATH = CV03_DIR / "xor_compare_decrypted.bmp"


def read_rgb(path):
    return np.array(Image.open(path).convert("RGB"))


def extract_bit_layer(image, bit):
    """提取第 bit 个二进制位（0 = 最低位），放大成 0/255 的黑白图。"""
    return (((image >> bit) & 1) * 255).astype(np.uint8)


def save_bit_layer(image, bit, name):
    """把某个位平面存成图片，返回保存路径。"""
    path = CV03_DIR / f"{name}_bit{bit}.png"
    Image.fromarray(extract_bit_layer(image, bit)).save(path)
    print("位平面图已保存：", path.name)
    return path


def compare_images(comb_path=COMB_PATH, reference_path=REFERENCE_PATH):
    comb = read_rgb(comb_path)
    reference = read_rgb(reference_path)

    print("待比较图片：", comb_path.name)
    print("参考图片：", reference_path.name)
    print("待比较图片尺寸：", comb.shape[1], "x", comb.shape[0])
    print("参考图片尺寸：", reference.shape[1], "x", reference.shape[0])
    print("通道数：", comb.shape[2], "和", reference.shape[2])

    if comb.shape != reference.shape:
        print("结论：两张图片的尺寸或通道数不同，无法逐像素异或。")
        return None

    # 异或具有自反性：加密图 XOR 密钥图 = 解密后的原图。
    decrypted = np.bitwise_xor(comb, reference)

    # 差异显著化：按异或结果的最大值自动拉伸到 0~255。
    # 固定倍数放大在差异很小时仍会一片漆黑，拉伸能保证最亮处一定是纯白。
    peak = int(decrypted.max())
    if peak == 0:
        print("提示：两张图完全相同（异或结果全为 0），请换另一张 comb 图片再试。")
        highlighted = decrypted
    else:
        highlighted = (decrypted.astype(np.float32) / peak * 255).astype(np.uint8)
    Image.fromarray(highlighted).save(OUTPUT_PATH)

    print("异或结果（解密图）已保存：", OUTPUT_PATH.name)
    print("异或结果尺寸：", decrypted.shape[1], "x", decrypted.shape[0])
    print("异或结果最大值：", peak, "  非零点数：", int((decrypted != 0).sum()))
    print("异或公式：comb_15.bmp XOR 图3.2-0.bmp（结果已自动拉伸到全对比度）")

    report_differences(decrypted, comb, reference)

    # 幻灯片方法：直接取 comb 自己的最低位（第0层）得到水印。
    save_bit_layer(comb, 0, comb_path.stem)
    return highlighted


def report_differences(decrypted, comb, reference, sample=10):
    """统计差异分布，并打印前若干个有差异的像素。"""
    nonzero = decrypted != 0
    different_pixels = int(nonzero.any(axis=2).sum())
    total_pixels = decrypted.shape[0] * decrypted.shape[1]
    print("有差异的像素：", different_pixels, "/", total_pixels,
          "（%.2f%%）" % (different_pixels / total_pixels * 100))
    print("有差异的通道数：", int(nonzero.sum()), "/", decrypted.size)

    values, counts = np.unique(decrypted, return_counts=True)
    order = np.argsort(counts)[::-1][:8]
    print("最常见的异或值（值, 次数）：", [(int(values[i]), int(counts[i])) for i in order])

    row_idx, col_idx, ch_idx = np.nonzero(nonzero)
    table = np.column_stack([
        row_idx, col_idx, ch_idx,
        comb[nonzero], reference[nonzero], decrypted[nonzero],
    ])

    print("前 %d 个差异像素：" % min(sample, len(table)))
    for row in table[:sample]:
        r, c, ch, a_value, b_value, x_value = (int(v) for v in row)
        print("  行%3d 列%3d 通道%d  comb=%3d  参考=%3d  异或=%3d"
              % (r, c, ch, a_value, b_value, x_value))


if __name__ == "__main__":
    compare_images()
