"""3.4 数字水印应用 2：把纯英文文章（ASCII 文本）藏进彩色图片（LSB 最低有效位）。

算法：
    1. 文章按 ASCII 编码成 0~255 的字节，每个字节拆成 8 位二进制；
    2. 蓝色通道最低有效位（末位）改 1 对画面几乎没有影响，正好一格存 1 位，
       一个像素存 1 位，整张图可存"像素总数"位；
    3. 容量按图片大小自动计算：可嵌入字符数 = (蓝色通道像素数 - 32) // 8，
       最前面的 32 位是文件头，记录文章总位数，提取时才知道该读多长；
    4. 提取时只读蓝色通道最低位，拼回字符，结果应与原文完全一致。
    输出必须是 BMP/PNG 等无损格式，JPEG 的有损压缩会把最低位冲掉。

用法：
    python code/watermark_color_text.py               # 处理后弹窗，便于截屏
    python code/watermark_color_text.py --no-window   # 不开窗口
"""
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk


CV03_DIR = Path(__file__).resolve().parents[1]  # CV03 根目录
IMAGES_DIR = CV03_DIR / "images"                # 图片目录
WATERMARK_DIR = IMAGES_DIR / "watermark"        # 水印相关图片
TEXT_DIR = CV03_DIR / "text"                    # 文本素材
IMAGE_PATH = IMAGES_DIR / "shared" / "test.jpg"                # 公共素材图片
TEXT_PATH = TEXT_DIR / "article.txt"
OUTPUT_PATH = WATERMARK_DIR / "color_text_watermarked.bmp"
HEADER_BITS = 32  # 文件头：用 32 位记录文章一共多少位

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


def ask_open_text(title):
    """弹出对话框选择一个文本文件；取消返回 None。"""
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(
        title=title, filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")], parent=root)
    root.destroy()
    return Path(path) if path else None


def load_text(text_path=TEXT_PATH):
    """读取文章，并确认是纯 ASCII 文本（每个字符正好 1 个字节）。"""
    try:
        text = text_path.read_bytes().decode("ascii")
    except UnicodeDecodeError as error:
        raise ValueError("文章必须是纯英文（ASCII）文本，不能含中文等非 ASCII 字符。") from error
    print("文章文件：", text_path.name, "  字符数（= 字节数）：", len(text))
    return text


def text_to_bits(text):
    """文本 -> 0/1 位序列：每个字符先变成 8 位二进制。"""
    return np.unpackbits(np.frombuffer(text.encode("ascii"), dtype=np.uint8))


def bits_to_text(bits):
    """0/1 位序列 -> 文本：每 8 位拼回 1 个字节，再按 ASCII 解码。"""
    bits = np.asarray(bits, dtype=np.uint8)
    usable = bits.size - bits.size % 8
    return np.packbits(bits[:usable]).tobytes().decode("ascii")


def embed_text(image_path, text, output_path):
    """把文本写进蓝色通道最低有效位。"""
    pixels = np.array(Image.open(image_path).convert("RGB"), dtype=np.uint8)
    height, width = pixels.shape[:2]
    capacity_bits = height * width  # 只用蓝色通道：每像素 1 位
    max_characters = max(0, (capacity_bits - HEADER_BITS) // 8)

    print("-" * 64)
    print("图片：", image_path.name, "  尺寸：%d x %d（宽 x 高）" % (width, height))
    print("像素总数：", capacity_bits, "  可嵌入位数（蓝色通道最低位）：", capacity_bits)
    print("自动计算得到最大可嵌入字符数：(%d - %d) // 8 = %d 个字符"
          % (capacity_bits, HEADER_BITS, max_characters))

    payload = text_to_bits(text)
    header = np.unpackbits(np.array([payload.size], dtype=">u4").view(np.uint8))
    all_bits = np.concatenate([header, payload])
    print("文章 %d 字节 -> %d 位，加 32 位文件头共 %d 位，占容量的 %.2f%%"
          % (len(text), payload.size, all_bits.size,
             all_bits.size / capacity_bits * 100))
    if all_bits.size > capacity_bits:
        raise ValueError("文章太长，当前图片装不下，请换更大的图片或缩短文章。")

    # pixels 按 C 顺序展开成 [R,G,B, R,G,B, ...]，[2::3] 正好是蓝色通道，
    # 而且是视图，改它就等于改 pixels 本身。
    blue = pixels.reshape(-1)[2::3]
    blue[:all_bits.size] = (blue[:all_bits.size] & 0xFE) | all_bits

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    watermarked = Image.fromarray(pixels)
    watermarked.save(output_path)  # BMP 无损，最低位不会被破坏
    print("含水印彩色图已保存：", output_path.name)
    return watermarked


def extract_text(image_path):
    """从含水印图中读回文本：只取蓝色通道最低位。"""
    pixels = np.array(Image.open(image_path).convert("RGB"), dtype=np.uint8)
    blue = pixels.reshape(-1)[2::3]
    payload_length = int("".join(str(b) for b in blue[:HEADER_BITS] & 1), 2)
    return bits_to_text(blue[HEADER_BITS:HEADER_BITS + payload_length] & 1)


def show_window(items, caption):
    """把结果图片并排显示，方便直接截屏。"""
    window = tk.Tk()
    window.title("3.4 数字水印应用 2：把文章藏进彩色图")
    tk.Label(window, text=caption, justify="left",
             font=("Consolas", 10), anchor="w").pack(fill="x", padx=8, pady=6)

    frame = tk.Frame(window)
    frame.pack()
    holder = {}  # 保存 PhotoImage 引用，防止被回收
    for column, (path, title) in enumerate(items):
        image = Image.open(path).convert("RGB")
        image.thumbnail((420, 640), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(image)
        holder[column] = photo
        box = tk.Frame(frame)
        box.grid(row=0, column=column, padx=6)
        tk.Label(box, image=photo).pack()
        tk.Label(box, text=title).pack()
    window.mainloop()


def run(image_path=None, text_path=None, show=True):
    if image_path is None:
        image_path = ask_open_image("请选择要藏入文章的彩色图片（载体）")
        if image_path is None:
            print("没有选择图片，程序结束。")
            return None
    image_path = Path(image_path)
    if text_path is None:  # 默认文章不存在时改为弹窗选择
        text_path = TEXT_PATH if TEXT_PATH.exists() else ask_open_text(
            "未找到默认文章文件，请选择 ASCII 文本文件")
        if text_path is None:
            print("没有选择文本文件，程序结束。")
            return None
    output_path = (OUTPUT_PATH if image_path == IMAGE_PATH
                   else image_path.with_name(image_path.stem + "_color_text_watermarked.bmp"))

    try:
        text = load_text(text_path)
        watermarked = embed_text(image_path, text, output_path)
    except ValueError as error:  # 文章太长 / 含非 ASCII 字符
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("无法嵌入文章", str(error), parent=root)
        root.destroy()
        return None

    extracted = extract_text(output_path)
    print("提取结果与原文是否完全相同：", extracted == text)
    notify_saved("含水印彩色图已保存到：\n" + str(output_path.resolve()), "藏文章完成")

    if show:
        caption = ("图片 %d x %d（宽 x 高）  文章 %d 字符  "
                   "自动算得最大可嵌入 %d 字符（蓝色通道最低位）\n"
                   "文章占 %d 位（含 32 位文件头），占容量 %.2f%%   "
                   "提取结果与原文一致：%s"
                   % (watermarked.width, watermarked.height, len(text),
                      (watermarked.width * watermarked.height - HEADER_BITS) // 8,
                      text_to_bits(text).size + HEADER_BITS,
                      (text_to_bits(text).size + HEADER_BITS)
                      / (watermarked.width * watermarked.height) * 100,
                      extracted == text))
        show_window([(image_path, "1. 原图 " + image_path.name),
                     (output_path, "2. 含水印彩色图（LSB 藏文章）")], caption)
    return watermarked


if __name__ == "__main__":
    run(show="--no-window" not in sys.argv)
