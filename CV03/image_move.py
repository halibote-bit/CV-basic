"""3.1 图像沿垂直、水平和斜向连续移动。

使用 np.roll 将移出边界的像素从另一侧补回，因此图像中不会出现空白。
运行本文件后，窗口会依次演示向下、向右和右下方移动。
"""
from pathlib import Path
import tkinter as tk

import numpy as np
from PIL import Image, ImageTk


IMAGE_PATH = Path(__file__).resolve().parent.parent / "test.jpg"


def move_image(image_array, move_x, move_y):
    """移动图像，移出边界的内容从相反方向重新进入。"""
    return np.roll(image_array, shift=(move_y, move_x), axis=(0, 1))


def run_demo(image_path=IMAGE_PATH):
    image = Image.open(image_path).convert("RGB")
    original = np.array(image)

    window = tk.Tk()
    window.title("3.1 图像连续移动")
    label = tk.Label(window)
    label.pack()

    directions = [(0, 4), (4, 0), (4, 4)]
    direction_index = 0
    distance = 0

    def update():
        nonlocal direction_index, distance
        move_x, move_y = directions[direction_index]
        moved = move_image(original, distance * move_x, distance * move_y)
        photo = ImageTk.PhotoImage(Image.fromarray(moved))
        label.configure(image=photo)
        label.image = photo

        distance += 1
        if distance == 50:
            distance = 0
            direction_index = (direction_index + 1) % len(directions)
        window.after(60, update)

    update()
    window.mainloop()


if __name__ == "__main__":
    run_demo()
