import os
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageTk
import cv2

# 单图显示窗口的最大尺寸（约为屏幕四分之一大小，直接使用固定参数，可按需调整）
DISPLAY_MAX_W = 800
DISPLAY_MAX_H = 600

# 图像顶部标题栏高度（用于显示文件名，支持中文）
TITLE_BAR_H = 32

# OpenCV 窗口标题用英文：OpenCV 自身不支持中文标题，会显示成乱码，
# 中文文件名改为绘制在图像顶部的标题栏中。
CV2_WINDOW_TITLE = "Single Image (OpenCV)"

# 绘制中文标题所用的字体（Windows 自带字体，按顺序回退）
_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyh.ttf",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]


def safe_cv2_read(path):
    if not path:
        return None

    full_path = os.path.abspath(path)
    img = cv2.imread(full_path)
    if img is not None:
        return img

    try:
        with open(full_path, "rb") as f:
            data = f.read()
        arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
        if img is not None:
            return img
    except Exception:
        pass

    return None


def _load_cjk_font(size):
    """加载一个支持中文的字体，找不到时回退到 Pillow 默认字体。"""
    for font_path in _FONT_CANDIDATES:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _to_bgr3(img):
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img


def _add_title_bar(img_bgr, title, bar_h=TITLE_BAR_H):
    """在图像顶部绘制一条标题栏并返回新的 BGR 图像（用 Pillow 绘制，支持中文）。"""
    img_bgr = _to_bgr3(img_bgr)
    pil_img = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    canvas = Image.new("RGB", (pil_img.width, pil_img.height + bar_h), (32, 32, 32))
    canvas.paste(pil_img, (0, bar_h))
    draw = ImageDraw.Draw(canvas)
    draw.text((8, (bar_h - 20) // 2), title, font=_load_cjk_font(18), fill=(255, 255, 255))
    return cv2.cvtColor(np.array(canvas), cv2.COLOR_RGB2BGR)


def choose_image_path(title="选择图片"):
    root = tk.Tk()
    root.withdraw()
    root.update()
    path = filedialog.askopenfilename(
        title=title,
        filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff"), ("所有文件", "*.*")],
        parent=root,
    )
    root.destroy()
    return path


def show_error(message):
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("错误", message, parent=root)
    root.destroy()


def show_single_image_cv2():
    path = choose_image_path("单图像显示（OpenCV）")
    if not path:
        return

    img = safe_cv2_read(path)
    if img is None:
        show_error(f"无法读取图片：{path}\n请确认文件路径和文件格式正确，中文路径已兼容处理。")
        return

    title = os.path.basename(path)

    # 按固定最大尺寸等比缩小（预留标题栏高度），保证整幅图像在小窗口中完整可见
    h, w = img.shape[:2]
    scale = min(DISPLAY_MAX_W / w, (DISPLAY_MAX_H - TITLE_BAR_H) / h, 1.0)
    win_w = max(1, int(w * scale))
    win_h = max(1, int(h * scale))
    if scale < 1.0:
        img = cv2.resize(img, (win_w, win_h), interpolation=cv2.INTER_AREA)

    # 中文文件名绘制在图像顶部标题栏中（OpenCV 窗口标题不支持中文）
    img = _add_title_bar(img, title)
    win_h = img.shape[0]

    cv2.namedWindow(CV2_WINDOW_TITLE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(CV2_WINDOW_TITLE, win_w, win_h)
    cv2.imshow(CV2_WINDOW_TITLE, img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def show_single_image_tkinter():
    path = choose_image_path("单图像显示（Tkinter）")
    if not path:
        return

    try:
        image = Image.open(path)
        scale = min(DISPLAY_MAX_W / image.width, DISPLAY_MAX_H / image.height, 1.0)
        target_size = (max(1, int(image.width * scale)), max(1, int(image.height * scale)))
        resized = image.resize(target_size, Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)

        win = tk.Toplevel()
        win.title(os.path.basename(path))
        win.resizable(False, False)
        win.geometry(f"{target_size[0]}x{target_size[1]}")
        label = tk.Label(win, image=photo)
        label.image = photo
        label.pack()
        win.grab_set()
        win.wait_window()
    except Exception as exc:
        show_error(f"图片显示失败：{exc}")
