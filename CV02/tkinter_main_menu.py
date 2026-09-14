# -*- coding: utf-8 -*-
"""
2.1.2 窗体与菜单-1 —— 主窗体菜单(最简写法)

功能: 用 tkinter 建立一个"图像处理综合实验平台"主窗体,
      菜单栏包含: 文件 / 第2章 / 第3章 / 第4章 / 第5章 / 帮助,
      每个菜单项点击后, 在窗体中间的文字区显示对应信息。

运行方式:
    python tkinter_main_menu.py
"""
import tkinter as tk
from tkinter import filedialog, messagebox

from show_single_image import show_single_image_cv2, show_single_image_tkinter
from show_multi_images import show_multi_images_cv2, show_multi_images_tkinter
from mycode.image_move import run_demo as run_image_move_demo
from mycode.watermarked_analyse import (
    run as run_watermark_demo,
    embed_watermark,
    extract_watermark,
    WATERMARKED_PATH,
)
from mycode.xor_image_encrypt import encrypt_and_decrypt as run_xor_encrypt_demo




# 1. 创建主窗体
root = tk.Tk()
root.title("图像处理综合实验平台 —— 2.1.2 窗体与菜单-1")
root.geometry("980x620")

# 2. 中间的文字显示区: 菜单点了什么, 这里就显示什么
action_var = tk.StringVar(value="欢迎使用图像处理综合实验平台\n\n请通过上方主菜单选择要运行的功能或示例。")
label = tk.Label(root, textvariable=action_var, font=("Microsoft YaHei", 12),
                 justify="left", anchor="nw", padx=24, pady=20)
label.pack(fill="both", expand=True)


# 3. 一个小工具: 把文字显示到窗体中间
def show_action(title, detail):
    action_var.set(title + "\n\n" + detail)


# 4. 下面每个菜单项对应一个普通函数, 点哪个菜单就运行哪个函数

# ---- 文件菜单 ----
def cmd_open():
    path = filedialog.askopenfilename(
        title="打开图像文件",
        filetypes=[("图像文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff"), ("所有文件", "*.*")],
    )
    if path:
        show_action("文件 → 打开", "已选择图像:\n" + path + "\n(此处可接入图像读取/显示模块)")


def cmd_save():
    show_action("文件 → 保存", "保存功能已就绪\n(此处可写入处理结果文件)")


def cmd_exit():
    root.destroy()          # 关闭主窗体


# ---- 第2章菜单 ----
def cmd_image_move():
    try:
        show_action("图片移动", "已打开「图片移动」演示窗口\n\n在窗口中每点击一次, 图像沿当前方向移动一步,\n50 步后自动切换方向(下 → 右 → 右下循环)。")
        run_image_move_demo()
    except Exception as e:
        messagebox.showerror("图片移动", "运行失败:\n{}".format(e))


def cmd_watermark_run():
    try:
        show_action("数字水印 → 完整演示",
                    "完整流程: 生成黑白水印 -> 藏入图片最低有效位 -> 提取验证\n\n具体输出信息见控制台, 生成的图片保存在 images/watermark/ 目录。")
        run_watermark_demo()
    except Exception as e:
        messagebox.showerror("数字水印", "运行失败:\n{}".format(e))


def cmd_watermark_embed():
    try:
        show_action("数字水印 → 添加水印",
                    "把程序生成的水印写入载体图片(图3.2-0.bmp)的最低有效位,\n结果保存为 图3.2-0_watermarked.bmp。\n\n具体输出信息见控制台。")
        embed_watermark()
    except Exception as e:
        messagebox.showerror("数字水印", "运行失败:\n{}".format(e))


def cmd_watermark_extract():
    try:
        show_action("数字水印 → 提取水印",
                    "从含水印图片(图3.2-0_watermarked.bmp)中提取最低有效位,\n还原出黑白水印图。\n\n具体输出信息见控制台。")
        extract_watermark(WATERMARKED_PATH)
    except Exception as e:
        messagebox.showerror("数字水印", "运行失败:\n{}".format(e))


def cmd_xor_encrypt():
    try:
        show_action("图片异或加密解密",
                    "按提示先选择原图, 再选择密钥图片:\n加密图 = 原图 XOR 密钥, 再异或一次即可解密还原。\n\n结果图片保存在 images/encrypt/ 目录。")
        run_xor_encrypt_demo()
    except Exception as e:
        messagebox.showerror("图片异或加密解密", "运行失败:\n{}".format(e))


# ---- 第3章菜单 ----
def cmd_edge_detect():
    show_action("边缘检测", "功能: 边缘检测\n对应内部模块: ch3_edge_detect")


def cmd_contour_detect():
    show_action("轮廓检测", "功能: 轮廓检测\n对应内部模块: ch3_contour_detect")


def cmd_exam03_1():
    show_action("Exam03-1", "模块: exam03_1\n功能: 边缘检测\n\nExam03-1 模块被主窗体菜单成功引用。")


def cmd_exam03_2():
    show_action("Exam03-2", "模块: exam03_2\n功能: 轮廓检测\n\nExam03-2 模块被主窗体菜单成功引用。")


# ---- 第4章菜单 ----
def cmd_feature_detect():
    show_action("特征检测", "功能: 特征检测\n对应内部模块: ch4_feature_detect")


def cmd_face_detect():
    show_action("人脸检测", "功能: 人脸检测\n对应内部模块: ch4_face_detect")


def cmd_exam04_1():
    show_action("Exam04-1", "模块: exam04_1\n功能: 特征检测\n\nExam04-1 模块被主窗体菜单成功引用。")


def cmd_exam04_2():
    show_action("Exam04-2", "模块: exam04_2\n功能: 人脸检测\n\nExam04-2 模块被主窗体菜单成功引用。")


# ---- 第5章菜单 ----
def cmd_segmentation():
    show_action("图像分割", "功能: 图像分割\n对应内部模块: ch5_segmentation")


def cmd_exam05_1():
    show_action("Exam05-1", "模块: exam05_1\n功能: 图像分割\n\nExam05-1 模块被主窗体菜单成功引用。")


def cmd_exam05_2():
    show_action("Exam05-2", "模块: exam05_2\n功能: 图像分割\n\nExam05-2 模块被主窗体菜单成功引用。")


def cmd_exam05_3():
    show_action("Exam05-3", "模块: exam05_3\n功能: 图像分割\n\nExam05-3 模块被主窗体菜单成功引用。")


# ---- 帮助菜单 ----
def cmd_about():
    messagebox.showinfo("About", "图像处理综合实验平台 v1.0\nPython + tkinter 主窗体菜单演示")


def cmd_help():
    show_action("帮助", "请按各章菜单选择要运行的示例程序。\n菜单结构:\n文件 | 第2章 | 第3章 | 第4章 | 第5章 | 帮助")


# 5. 创建菜单栏(窗口顶部), 再往里面一个一个加菜单
menubar = tk.Menu(root)

# ---- 文件菜单 ----
file_menu = tk.Menu(menubar, tearoff=0)
file_menu.add_command(label="打开", command=cmd_open)
file_menu.add_command(label="保存", command=cmd_save)
file_menu.add_separator()                     # 分隔线
file_menu.add_command(label="Exit", command=cmd_exit)
menubar.add_cascade(label="文件", menu=file_menu)

# ---- 第2章菜单(带两个子菜单) ----
ch2_menu = tk.Menu(menubar, tearoff=0)

single_menu = tk.Menu(ch2_menu, tearoff=0)    # 子菜单: 单图像显示
single_menu.add_command(label="OpenCV 实现", command=show_single_image_cv2)
single_menu.add_command(label="Tkinter 实现", command=show_single_image_tkinter)
ch2_menu.add_cascade(label="单图像显示", menu=single_menu)

multi_menu = tk.Menu(ch2_menu, tearoff=0)     # 子菜单: 多图像显示
multi_menu.add_command(label="OpenCV 实现", command=show_multi_images_cv2)
multi_menu.add_command(label="Tkinter 实现", command=show_multi_images_tkinter)
ch2_menu.add_cascade(label="多图像显示", menu=multi_menu)

ch2_menu.add_command(label="图片移动", command=cmd_image_move)

watermark_menu = tk.Menu(ch2_menu, tearoff=0)   # 子菜单: 数字水印
watermark_menu.add_command(label="完整演示", command=cmd_watermark_run)
watermark_menu.add_command(label="添加水印", command=cmd_watermark_embed)
watermark_menu.add_command(label="提取水印", command=cmd_watermark_extract)
ch2_menu.add_cascade(label="数字水印", menu=watermark_menu)

ch2_menu.add_command(label="图片异或加密解密", command=cmd_xor_encrypt)

menubar.add_cascade(label="第2章 基本工具及基础知识", menu=ch2_menu)

# ---- 第3章菜单 ----
ch3_menu = tk.Menu(menubar, tearoff=0)
ch3_menu.add_command(label="边缘检测", command=cmd_edge_detect)
ch3_menu.add_command(label="轮廓检测", command=cmd_contour_detect)
ch3_menu.add_separator()
ch3_menu.add_command(label="Exam03-1", command=cmd_exam03_1)
ch3_menu.add_command(label="Exam03-2", command=cmd_exam03_2)
menubar.add_cascade(label="第3章", menu=ch3_menu)

# ---- 第4章菜单 ----
ch4_menu = tk.Menu(menubar, tearoff=0)
ch4_menu.add_command(label="特征检测", command=cmd_feature_detect)
ch4_menu.add_command(label="人脸检测", command=cmd_face_detect)
ch4_menu.add_separator()
ch4_menu.add_command(label="Exam04-1", command=cmd_exam04_1)
ch4_menu.add_command(label="Exam04-2", command=cmd_exam04_2)
menubar.add_cascade(label="第4章", menu=ch4_menu)

# ---- 第5章菜单 ----
ch5_menu = tk.Menu(menubar, tearoff=0)
ch5_menu.add_command(label="图像分割", command=cmd_segmentation)
ch5_menu.add_separator()
ch5_menu.add_command(label="Exam05-1", command=cmd_exam05_1)
ch5_menu.add_command(label="Exam05-2", command=cmd_exam05_2)
ch5_menu.add_command(label="Exam05-3", command=cmd_exam05_3)
menubar.add_cascade(label="第5章", menu=ch5_menu)

# ---- 帮助菜单 ----
help_menu = tk.Menu(menubar, tearoff=0)
help_menu.add_command(label="About", command=cmd_about)
help_menu.add_command(label="Help", command=cmd_help)
menubar.add_cascade(label="帮助", menu=help_menu)

# 6. 把菜单栏挂到主窗体上
root.config(menu=menubar)

# 7. 进入消息循环(让窗口一直显示)
root.mainloop()
