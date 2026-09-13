import os
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk
import cv2


def _safe_cv2_read(path):
    """兼容中文路径和 Windows 路径编码问题。"""
    if not path:
        return None

    normalized = os.path.abspath(path)
    img = cv2.imread(normalized)
    if img is not None:
        return img

    try:
        with open(normalized, "rb") as f:
            data = f.read()
        arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
        if img is not None:
            return img
    except Exception:
        pass

    return None


def _choose_image_paths(title="选择图片"):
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


def _show_error(message):
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("错误", message, parent=root)
    root.destroy()


def show_multi_images_cv2():
    paths = _choose_image_paths("多图像显示（OpenCV）")
    if not paths:
        return

    opened = 0
    for path in paths:
        img = _safe_cv2_read(path)
        if img is None:
            continue
        cv2.imshow(os.path.basename(path), img)
        opened += 1

    if opened == 0:
        _show_error("没有成功读取任何图片。")
        return

    cv2.waitKey(0)
    cv2.destroyAllWindows()


def show_multi_images_tkinter():
    paths = _choose_image_paths("多图像显示（Tkinter）")
    if not paths:
        return

    win = tk.Toplevel()
    win.title("多图像显示")
    win.geometry("960x540")

    canvas = tk.Canvas(win)
    vbar = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
    hbar = tk.Scrollbar(win, orient="horizontal", command=canvas.xview)
    canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)

    content = tk.Frame(canvas)
    canvas.create_window((0, 0), window=content, anchor="nw")

    for path in paths:
        frame = tk.Frame(content, bd=1, relief="solid", padx=10, pady=10)
        frame.pack(fill="x", pady=6, padx=8)

        try:
            img = Image.open(path)
            img.thumbnail((180, 140))
            photo = ImageTk.PhotoImage(img)
            label = tk.Label(frame, image=photo)
            label.image = photo
            label.pack(side="left")
        except Exception:
            missing = tk.Label(frame, text="图片加载失败", width=18, height=6, bg="#f0f0f0")
            missing.pack(side="left")

        name = os.path.basename(path)
        tk.Label(frame, text=name, justify="left", anchor="w", font=("Microsoft YaHei", 10), width=40).pack(
            side="left", padx=(12, 0), fill="x", expand=True
        )

    content.update_idletasks()
    canvas.config(scrollregion=canvas.bbox("all"))
    canvas.pack(side="left", fill="both", expand=True)
    vbar.pack(side="right", fill="y")
    hbar.pack(side="bottom", fill="x")
    win.grab_set()
