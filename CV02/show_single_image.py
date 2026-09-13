import os
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk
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
    cv2.imshow(title, img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def show_single_image_tkinter():
    path = choose_image_path("单图像显示（Tkinter）")
    if not path:
        return

    try:
        image = Image.open(path)
        max_w = 900
        max_h = 600
        scale = min(1.0, max_w / image.width, max_h / image.height)
        target_size = (max(1, int(image.width * scale)), max(1, int(image.height * scale)))
        resized = image.resize(target_size, Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)

        win = tk.Toplevel()
        win.title(os.path.basename(path))
        win.geometry(f"{target_size[0] + 30}x{target_size[1] + 40}")
        label = tk.Label(win, image=photo)
        label.image = photo
        label.pack(padx=10, pady=10)
        win.grab_set()
        win.wait_window()
    except Exception as exc:
        show_error(f"图片显示失败：{exc}")
