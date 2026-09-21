"""3.1 图像沿垂直、水平和斜向移动。

使用 np.roll 将移出边界的像素从另一侧补回，因此图像中不会出现空白。
运行本文件后，每点击一次窗口，图像会沿当前方向移动一步；
移动 50 步后自动切换到下一个方向（下、右、右下循环）。
"""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import numpy as np
from PIL import Image, ImageTk


#IMAGES_DIR = Path(__file__).resolve().parents[1] / "images"  # CV03/images
#IMAGE_PATH = IMAGES_DIR / "shared" / "test.jpg"             # 公共素材


def move_image(image_array, move_x, move_y):
    """移动图像，移出边界的内容从相反方向重新进入。"""
    return np.roll(image_array, shift=(move_y, move_x), axis=(0, 1))


def run_demo(image_path=None):
    """演示窗口。image_path 不给时弹出对话框选择图片（本演示不生成文件）。"""


    if image_path is None:
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(
            title="请选择要移动的图片",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff"),
                       ("所有文件", "*.*")],
            parent=root,
        )
        root.destroy()
        if not path:
            print("没有选择图片，程序结束。")
            return None
        image_path = Path(path)
    image = Image.open(image_path).convert("RGB")

    
    original = np.array(image)

    window = tk.Tk()
    window.title("3.1 图像移动（点击一次移动一步）")
    label = tk.Label(window)
    label.pack()

    directions = [(0, 4), (4, 0), (4, 4)]
    direction_index = 0
    distance = 0

    holder = {}  # 保存 PhotoImage 引用，防止被垃圾回收

    def show(image_array):
        photo = ImageTk.PhotoImage(Image.fromarray(image_array))
        label.configure(image=photo)
        holder["photo"] = photo

    def step(event=None):
        """点击一次，沿当前方向移动一步。"""
        nonlocal direction_index, distance
        move_x, move_y = directions[direction_index]
        moved = move_image(original, distance * move_x, distance * move_y)
        show(moved)

        distance += 1
        if distance == 50:
            distance = 0
            direction_index = (direction_index + 1) % len(directions)

    show(original)  # 先显示原图
    window.bind("<Button-1>", step)  # 点击窗口任意位置触发一次移动
    window.mainloop()


if __name__ == "__main__":
    run_demo()
