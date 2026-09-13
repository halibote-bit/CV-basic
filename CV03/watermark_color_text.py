"""3.4 把纯英文文章嵌入彩色图片。

文章的每个字符转换为 8 位二进制，依次写入彩色图像蓝色通道的最低位。
程序根据图片像素数量自动计算最多可嵌入的字符数，并在容量不足时提示。
"""
from pathlib import Path

import numpy as np
from PIL import Image


CV03_DIR = Path(__file__).resolve().parent
IMAGE_PATH = CV03_DIR.parent / "test.jpg"
TEXT_PATH = CV03_DIR / "article.txt"
OUTPUT_PATH = CV03_DIR / "color_text_watermarked.bmp"
EXTRACTED_PATH = CV03_DIR / "article_extracted.txt"


def text_to_bits(text):
    data = text.encode("ascii")
    return [int(bit) for byte in data for bit in f"{byte:08b}"]


def bits_to_text(bits):
    values = []
    for start in range(0, len(bits), 8):
        byte = bits[start:start + 8]
        if len(byte) < 8:
            break
        values.append(int("".join(str(bit) for bit in byte), 2))
    return bytes(values).decode("ascii")


def embed_text(image, text):
    try:
        text.encode("ascii")
    except UnicodeEncodeError as error:
        raise ValueError("文章必须是纯英文文本，不能包含中文或其他非 ASCII 字符。") from error

    pixels = np.array(image.convert("RGB"))
    payload = text_to_bits(text)
    header = [int(bit) for bit in f"{len(payload):032b}"]
    all_bits = header + payload
    capacity = pixels.shape[0] * pixels.shape[1]
    max_characters = max(0, (capacity - 32) // 8)
    print("图片最多可嵌入字符数：", max_characters)

    if len(all_bits) > capacity:
        raise ValueError("文章太长，请缩短文章或换一张更大的彩色图片。")

    blue_channel = pixels[:, :, 2].reshape(-1)
    blue_channel[:len(all_bits)] = (
        (blue_channel[:len(all_bits)] & 254) | np.array(all_bits, dtype=np.uint8)
    )
    return Image.fromarray(pixels)


def extract_text(image):
    pixels = np.array(image.convert("RGB"))
    blue_channel = pixels[:, :, 2].reshape(-1)
    payload_length = int("".join(str(bit) for bit in (blue_channel[:32] & 1)), 2)
    payload = blue_channel[32:32 + payload_length] & 1
    return bits_to_text(payload.tolist())


def run(image_path=IMAGE_PATH, text_path=TEXT_PATH):
    text = text_path.read_text(encoding="ascii")
    watermarked = embed_text(Image.open(image_path), text)
    watermarked.save(OUTPUT_PATH)

    extracted_text = extract_text(watermarked)
    EXTRACTED_PATH.write_text(extracted_text, encoding="ascii")
    print("彩色图数字水印已保存：", OUTPUT_PATH)
    print("提取文字已保存：", EXTRACTED_PATH)


if __name__ == "__main__":
    run()
