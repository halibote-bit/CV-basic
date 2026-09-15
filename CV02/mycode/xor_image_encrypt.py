"""使用异或运算进行图片加密和解密。

原理：
    加密图片 = 原图片 XOR 密钥图片
    解密图片 = 加密图片 XOR 同一张密钥图片

因为 XOR 两次会恢复原来的数值，所以解密结果应与原图完全相同。
"""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image


CV03_DIR = Path(__file__).resolve().parents[1]  # CV03 根目录
IMAGES_DIR = CV03_DIR / "images"                # 图片目录
ENCRYPT_DIR = IMAGES_DIR / "encrypt"            # 加密相关图片
IMAGE_PATH = IMAGES_DIR / "shared" / "test.jpg" # 公共素材图片
KEY_PATH = ENCRYPT_DIR / "xor_key.bmp"
ENCRYPTED_PATH = ENCRYPT_DIR / "xor_encrypted.bmp"
DECRYPTED_PATH = ENCRYPT_DIR / "xor_decrypted.bmp"


def xor_image(image_array, key_array):
    """对图片和密钥的每一个像素、每一个通道进行异或。"""
    return np.bitwise_xor(image_array, key_array)


def choose_image(title):
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(
        title=title,
        filetypes=[
            ("图片文件", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff"),
            ("所有文件", "*.*"),
        ],
        parent=root,
    )
    root.destroy()
    return Path(path) if path else None


def notify_saved(message, title="处理完成"):
    """弹窗告知处理后的文件位置。"""
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo(title, message, parent=root)
    root.destroy()


def encrypt_and_decrypt(image_path=None, key_path=None):
    if image_path is None:
        image_path = choose_image("请选择原图")
    if key_path is None:
        key_path = choose_image("请选择密钥图片")
    if image_path is None or key_path is None:
        print("没有选择原图或密钥图片，程序结束。")
        return

    original = np.array(Image.open(image_path).convert("RGB"), dtype=np.uint8)
    key_image = Image.open(key_path).convert("RGB")
    # 将密钥调整为原图大小，保证每个像素都有对应的密钥。
    key_image = key_image.resize(
        (original.shape[1], original.shape[0]), Image.Resampling.NEAREST
    )
    key = np.array(key_image, dtype=np.uint8)

    encrypted = xor_image(original, key)
    decrypted = xor_image(encrypted, key)

    ENCRYPT_DIR.mkdir(parents=True, exist_ok=True)
    Image.fromarray(key).save(KEY_PATH)
    Image.fromarray(encrypted).save(ENCRYPTED_PATH)
    Image.fromarray(decrypted).save(DECRYPTED_PATH)

    same = np.array_equal(original, decrypted)
    print("原图：", image_path)
    print("选择的密钥图：", key_path)
    print("保存的密钥图：", KEY_PATH)
    print("加密图：", ENCRYPTED_PATH)
    print("解密图：", DECRYPTED_PATH)
    print("解密结果是否与原图完全相同：", same)
    notify_saved(
        "处理完成，生成的文件：\n\n"
        "1. 保存的密钥图：\n" + str(KEY_PATH.resolve()) + "\n\n"
        "2. 加密图：\n" + str(ENCRYPTED_PATH.resolve()) + "\n\n"
        "3. 解密图：\n" + str(DECRYPTED_PATH.resolve()) + "\n\n"
        "解密结果与原图完全相同：" + str(same),
        "图片异或加密解密完成")

    return original, key, encrypted, decrypted


if __name__ == "__main__":
    encrypt_and_decrypt()
