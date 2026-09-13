import os
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageTk
import cv2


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


# 多图显示固定尺寸：左半放一张图，右半上下各放一张图（一次最多显示三张）
COLLAGE_W = 960
COLLAGE_H = 540
LEFT_W = COLLAGE_W // 2
RIGHT_W = COLLAGE_W - LEFT_W
HALF_H = COLLAGE_H // 2

# 每张图顶部标题栏高度（用于显示文件名，支持中文）
TITLE_BAR_H = 30

# OpenCV 窗口标题用英文：OpenCV 不支持中文标题，会显示成乱码，
# 中文文件名改为绘制在每张图顶部的标题栏中。
CV2_WINDOW_TITLE = "Multiple Images (OpenCV)"

# 绘制中文标题所用的字体（Windows 自带字体，按顺序回退）
_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyh.ttf",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]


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


def _fit_to_box(img, box_w, box_h):
    h, w = img.shape[:2]
    scale = min(box_w / w, box_h / h)
    size = (max(1, int(w * scale)), max(1, int(h * scale)))
    return cv2.resize(img, size, interpolation=cv2.INTER_AREA)


def _paste_center(canvas, img, x, y, box_w, box_h):
    ih, iw = img.shape[:2]
    ox = x + (box_w - iw) // 2
    oy = y + (box_h - ih) // 2
    canvas[oy:oy + ih, ox:ox + iw] = img


def _add_title_bar(img_bgr, title, bar_h=TITLE_BAR_H):
    """在图像顶部绘制一条标题栏并返回新的 BGR 图像（用 Pillow 绘制，支持中文）。"""
    pil_img = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    canvas = Image.new("RGB", (pil_img.width, pil_img.height + bar_h), (32, 32, 32))
    canvas.paste(pil_img, (0, bar_h))
    draw = ImageDraw.Draw(canvas)
    draw.text((8, (bar_h - 18) // 2), title, font=_load_cjk_font(16), fill=(255, 255, 255))
    return cv2.cvtColor(np.array(canvas), cv2.COLOR_RGB2BGR)


def choose_image_paths(title="选择图片"):
    root = tk.Tk()
    root.withdraw()
    root.update()
    paths = filedialog.askopenfilenames(
        title=title,
        filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff"), ("所有文件", "*.*")],
        parent=root,
    )
    root.destroy()
    return list(paths)


def show_error(message):
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("错误", message, parent=root)
    root.destroy()


def show_multi_images_cv2():
    paths = choose_image_paths("多图像显示（OpenCV）")
    if not paths:
        return

    # 一次最多取三张：左半一张，右半上下各一张，合成到同一个窗口
    paths = paths[:3]
    collage = np.full((COLLAGE_H, COLLAGE_W, 3), 40, dtype=np.uint8)
    boxes = [
        (0, 0, LEFT_W, COLLAGE_H),                 # 左半
        (LEFT_W, 0, RIGHT_W, HALF_H),              # 右上
        (LEFT_W, HALF_H, RIGHT_W, COLLAGE_H - HALF_H),  # 右下
    ]

    opened = 0
    for path, (x, y, box_w, box_h) in zip(paths, boxes):
        img = safe_cv2_read(path)
        if img is None:
            continue
        img = _to_bgr3(img)
        # 预留标题栏高度做等比缩放，再把中文文件名绘制到每张图顶部
        img = _fit_to_box(img, box_w, max(1, box_h - TITLE_BAR_H))
        img = _add_title_bar(img, os.path.basename(path))
        _paste_center(collage, img, x, y, box_w, box_h)
        opened += 1

    if opened == 0:
        show_error("没有成功读取任何图片。")
        return

    cv2.namedWindow(CV2_WINDOW_TITLE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(CV2_WINDOW_TITLE, COLLAGE_W, COLLAGE_H)
    cv2.imshow(CV2_WINDOW_TITLE, collage)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def show_multi_images_tkinter():
    paths = choose_image_paths("多图像显示（Tkinter）")
    if not paths:
        return

    # 一次最多取三张：左半一张，右半上下各一张，放在同一个框里
    paths = paths[:3]

    win = tk.Toplevel()
    win.title("多图像显示（左一右二）")
    win.resizable(False, False)

    body = tk.Frame(win, bd=1, relief="solid")
    body.pack(padx=8, pady=8)

    left = tk.Frame(body, width=LEFT_W, height=COLLAGE_H, bd=1, relief="solid")
    left.grid(row=0, column=0, rowspan=2)
    left.grid_propagate(False)

    right_top = tk.Frame(body, width=RIGHT_W, height=HALF_H, bd=1, relief="solid")
    right_top.grid(row=0, column=1)
    right_top.grid_propagate(False)

    right_bottom = tk.Frame(body, width=RIGHT_W, height=COLLAGE_H - HALF_H, bd=1, relief="solid")
    right_bottom.grid(row=1, column=1)
    right_bottom.grid_propagate(False)

    slots = [
        (left, LEFT_W, COLLAGE_H),
        (right_top, RIGHT_W, HALF_H),
        (right_bottom, RIGHT_W, COLLAGE_H - HALF_H),
    ]
    for index, (frame, box_w, box_h) in enumerate(slots):
        if index < len(paths):
            _place_image(frame, paths[index], box_w, box_h)
        else:
            tk.Label(frame, text="（未选择图片）", bg="#f0f0f0", fg="#888888").pack(expand=True)

    win.grab_set()


def _place_image(frame, path, box_w, box_h):
    # 顶部显示图片文件名（中文标题，Tkinter 对中文支持良好）
    tk.Label(frame, text=os.path.basename(path), bg="#203050", fg="#FFFFFF",
             font=("Microsoft YaHei", 10), anchor="w").pack(fill="x")
    try:
        img = Image.open(path).convert("RGB")
        scale = min(box_w / img.width, (box_h - TITLE_BAR_H) / img.height)
        size = (max(1, int(img.width * scale)), max(1, int(img.height * scale)))
        img = img.resize(size, Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        label = tk.Label(frame, image=photo, bg="#000000")
        label.image = photo
        label.pack(expand=True)
    except Exception:
        tk.Label(frame, text="图片加载失败", bg="#f0f0f0", fg="#888888").pack(expand=True)
