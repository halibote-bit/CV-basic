# -*- coding: utf-8 -*-
"""
2.1.2 窗体与菜单-1 —— 主窗体菜单内容、样式

功能说明
--------
1) 用 tkinter 建立一个"图像处理综合实验平台"主窗体;
2) 通过主窗体菜单(文件 / 第2章 / 第3章 / 第4章 / 第5章 / ... / 帮助),
   把本课程各章主要学习内容(Exam 系列算法示例)联系起来;
3) 体会大规模 Python 程序设计"模块"的应用(引用):
   每个菜单项都相当于一个"模块入口",点击后统一转发给对应的处理函数,
   便于把多个独立示例程序集成到同一个软件界面中。

运行方式
--------
    python tkinter_main_menu.py

说明: 界面中采用"按钮模拟菜单栏 + Menu.tk_popup 弹出下拉菜单"的做法,
以便仿照讲义中"蓝色菜单按钮、米黄色下拉菜单"的自绘样式;
实际项目中也可以直接用 root.config(menu=menubar) 挂接系统原生菜单,
两种写法在本文件的 build_menu_legacy() 中作为对照给出。
"""
import tkinter as tk
from tkinter import filedialog, messagebox

from show_single_image import show_single_image_cv2, show_single_image_tkinter
from show_multi_images import show_multi_images_cv2, show_multi_images_tkinter

# ---------------- 配色(贴近讲义界面) ----------------
C_BLUE = "#1F4E9C"
C_BLUE_D = "#173D7A"
C_WHITE = "#FFFFFF"
C_MENU_BG = "#FBF3D9"
C_MENU_FG = "#17427F"
C_YELLOW = "#FFD966"
C_TITLE = "#DDEBF7"
C_BODY = "#FFFFFF"
C_GREEN = "#2E7D32"

EXAM_MAP = {
    "Exam02-1": "exam02_1",
    "Exam03-1": "exam03_1",
    "Exam03-2": "exam03_2",
    "Exam04-1": "exam04_1",
    "Exam04-2": "exam04_2",
    "Exam05-1": "exam05_1",
    "Exam05-2": "exam05_2",
    "Exam05-3": "exam05_3",
}

root = tk.Tk()
action_var = tk.StringVar(value="欢迎使用图像处理综合实验平台\n\n请通过上方主菜单选择要运行的功能或示例。")
status_var = tk.StringVar(value="就绪")


def show_action(title, detail):
    action_var.set(f"{title}\n\n{detail}")
    status_var.set(f"当前菜单: {title}")


def open_menu(button, builder):
    menu = tk.Menu(root, tearoff=0, bg=C_MENU_BG, fg=C_MENU_FG,
                   activebackground=C_BLUE, activeforeground=C_WHITE,
                   bd=1, relief="solid", font=("Microsoft YaHei", 10))
    builder(menu)

    x = button.winfo_rootx()
    y = button.winfo_rooty() + button.winfo_height()
    menu.tk_popup(x, y)


def cmd_open():
    path = filedialog.askopenfilename(
        title="打开图像文件",
        filetypes=[("图像文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff"), ("所有文件", "*.*")],
    )
    if path:
        show_action("文件 → 打开", f"已选择图像:\n{path}\n(此处可接入图像读取/显示模块)")


def cmd_save():
    show_action("文件 → 保存", "保存功能已就绪\n(此处可写入处理结果文件)")


def cmd_popup():
    top = tk.Toplevel(root)
    top.title("弹出式窗体示例")
    top.geometry(f"320x160+{root.winfo_rootx() + 160}+{root.winfo_rooty() + 160}")
    top.configure(bg=C_YELLOW)
    tk.Label(top, text="这是一个弹出式窗体", bg=C_YELLOW, fg="#4A2E00",
             font=("Microsoft YaHei", 12, "bold")).pack(pady=24)
    tk.Button(top, text="关闭", bg=C_BLUE, fg=C_WHITE, command=top.destroy).pack()


def exam_run(exam_no, topic):
    def run():
        module = EXAM_MAP[exam_no]
        show_action(exam_no, f"模块: {module}\n功能: {topic}\n\n在实际项目中，可写成:\n    from {module} import run\n    run()\n\n{exam_no} 模块被主窗体菜单成功引用。")
    return run


def func_run(name, module_hint):
    def run():
        show_action(name, f"功能: {name}\n对应内部模块: {module_hint}\n\n该菜单项已绑定到具体处理函数。")
    return run


def cmd_about():
    messagebox.showinfo("About", "图像处理综合实验平台 v1.0\nPython + tkinter 主窗体菜单演示")


def cmd_help():
    show_action("帮助", "请按各章菜单选择要运行的示例程序。\n菜单结构:\n文件 | 第2章 | 第3章 | 第4章 | 第5章 | …… | 帮助")


def menu_file(menu):
    menu.add_command(label="打开", command=cmd_open)
    menu.add_command(label="保存", command=cmd_save)
    menu.add_separator()
    menu.add_command(label="Exit", command=root.destroy)


def menu_ch2(menu):
    # 单图像显示：级联子菜单，保留 OpenCV / Tkinter 两种实现
    single_menu = tk.Menu(menu, tearoff=0, bg=C_MENU_BG, fg=C_MENU_FG,
                          activebackground=C_BLUE, activeforeground=C_WHITE,
                          bd=1, relief="solid", font=("Microsoft YaHei", 10))
    single_menu.add_command(label="OpenCV 实现", command=show_single_image_cv2)
    single_menu.add_command(label="Tkinter 实现", command=show_single_image_tkinter)

    # 多图像显示：级联子菜单，保留 OpenCV / Tkinter 两种实现
    multi_menu = tk.Menu(menu, tearoff=0, bg=C_MENU_BG, fg=C_MENU_FG,
                         activebackground=C_BLUE, activeforeground=C_WHITE,
                         bd=1, relief="solid", font=("Microsoft YaHei", 10))
    multi_menu.add_command(label="OpenCV 实现", command=show_multi_images_cv2)
    multi_menu.add_command(label="Tkinter 实现", command=show_multi_images_tkinter)

    menu.add_cascade(label="单图像显示", menu=single_menu)
    menu.add_cascade(label="多图像显示", menu=multi_menu)


def menu_ch3(menu):
    menu.add_command(label="边缘检测", command=func_run("边缘检测", "ch3_edge_detect"))
    menu.add_command(label="轮廓检测", command=func_run("轮廓检测", "ch3_contour_detect"))
    menu.add_separator()
    menu.add_command(label="Exam03-1", command=exam_run("Exam03-1", "边缘检测"))
    menu.add_command(label="Exam03-2", command=exam_run("Exam03-2", "轮廓检测"))
    menu.add_command(label="…", state="disabled")


def menu_ch4(menu):
    menu.add_command(label="特征检测", command=func_run("特征检测", "ch4_feature_detect"))
    menu.add_command(label="人脸检测", command=func_run("人脸检测", "ch4_face_detect"))
    menu.add_separator()
    menu.add_command(label="Exam04-1", command=exam_run("Exam04-1", "特征检测"))
    menu.add_command(label="Exam04-2", command=exam_run("Exam04-2", "人脸检测"))
    menu.add_command(label="…", state="disabled")


def menu_ch5(menu):
    menu.add_command(label="图像分割", command=func_run("图像分割", "ch5_segmentation"))
    menu.add_separator()
    menu.add_command(label="Exam05-1", command=exam_run("Exam05-1", "图像分割"))
    menu.add_command(label="Exam05-2", command=exam_run("Exam05-2", "图像分割"))
    menu.add_command(label="Exam05-3", command=exam_run("Exam05-3", "图像分割"))
    menu.add_command(label="…", state="disabled")


def menu_placeholder(menu):
    menu.add_command(label="(空白占位菜单)", state="disabled")


def menu_help(menu):
    menu.add_command(label="About", command=cmd_about)
    menu.add_command(label="Help", command=cmd_help)


def build_ui():
    root.title("图像处理综合实验平台 —— 2.1.2 窗体与菜单-1")
    root.geometry("980x620")
    root.minsize(820, 520)
    root.configure(bg=C_BODY)

    header = tk.Frame(root, bg=C_BODY)
    header.pack(fill="x", padx=12, pady=(12, 4))

    title_box = tk.Label(header, text="  2.1.2 窗体与菜单-1  ", bg=C_TITLE, fg="#0B3D91",
                         font=("Microsoft YaHei", 13, "bold"))
    title_box.pack(side="left")

    tag = tk.Label(header, text="  1) 主窗体菜单设计  ", bg=C_YELLOW, fg="#4A2E00",
                   font=("Microsoft YaHei", 11, "bold"), highlightthickness=1,
                   highlightbackground="#E6B800", padx=4, pady=2)
    tag.pack(side="right")

    title_text = tk.Label(header, text="主窗体菜单内容、样式", bg=C_BODY, fg=C_GREEN,
                          font=("Microsoft YaHei", 14, "bold"))
    title_text.pack(side="left", padx=(16, 0))

    bar = tk.Frame(root, bg=C_BLUE)
    bar.pack(fill="x", padx=12, pady=4)

    menu_defs = [
        ("文件", menu_file),
        ("第2章", menu_ch2),
        ("第3章", menu_ch3),
        ("第4章", menu_ch4),
        ("第5章", menu_ch5),
        ("……", menu_placeholder),
        ("帮助", menu_help),
    ]

    for text, builder in menu_defs:
        btn = tk.Button(bar, text=text, font=("Microsoft YaHei", 11), fg=C_WHITE, bg=C_BLUE,
                       activeforeground=C_WHITE, activebackground=C_BLUE_D, bd=0,
                       highlightthickness=0, cursor="hand2", padx=16, pady=4)
        btn.configure(command=lambda btn=btn, builder=builder: open_menu(btn, builder))
        btn.pack(side="left", fill="y")

    body = tk.Frame(root, bg=C_BODY)
    body.pack(fill="both", expand=True, padx=12, pady=6)

    left = tk.Frame(body, bg="#F4F7FB", highlightthickness=1, highlightbackground="#CBD6E4")
    left.pack(side="left", fill="both", expand=True)

    tk.Label(left, textvariable=action_var, bg="#F4F7FB", fg="#33506E",
             font=("Microsoft YaHei", 12), justify="left", anchor="nw",
             padx=24, pady=20).pack(fill="both", expand=True)

    right = tk.Frame(body, bg=C_BLUE, padx=10, pady=10)
    right.pack(side="right", fill="y", padx=(10, 0))
    tk.Label(right, text="解决应用程序\n界面问题", bg=C_BLUE, fg=C_WHITE,
             font=("Microsoft YaHei", 13, "bold"), justify="center").pack()

    footer = tk.Frame(root, bg=C_BODY)
    footer.pack(fill="x", padx=12)
    tk.Label(footer, text="通过主窗体菜单，将本课程主要学习内容联系起来",
             bg=C_BODY, fg=C_GREEN, font=("Microsoft YaHei", 10)).pack(anchor="w")
    tk.Label(footer, text="掌握大规模 python 程序设计\"模块\"的应用(引用)",
             bg=C_BODY, fg=C_GREEN, font=("Microsoft YaHei", 10)).pack(anchor="w")

    tk.Label(root, textvariable=status_var, anchor="w", bg="#E9EEF5", fg="#5A6B7B",
             font=("Microsoft YaHei", 9), padx=8).pack(fill="x", side="bottom")


if __name__ == "__main__":
    build_ui()
    root.mainloop()
