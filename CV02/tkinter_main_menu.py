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
C_BLUE    = "#1F4E9C"   # 主菜单按钮蓝
C_BLUE_D  = "#173D7A"   # 悬停/按下深蓝
C_WHITE   = "#FFFFFF"
C_MENU_BG = "#FBF3D9"   # 下拉菜单米黄色(仿木纹)
C_MENU_FG = "#17427F"   # 菜单文字深蓝
C_YELLOW  = "#FFD966"   # 右上角黄色标签
C_TITLE   = "#DDEBF7"   # 标题框浅蓝
C_BODY    = "#FFFFFF"
C_GREEN   = "#2E7D32"   # 要点勾选绿

SEP = "separator"       # 分组用分隔线标记

EXAM_MAP = {            # 各章 Exam 示例 -> 所引用的"模块"说明
    "Exam02-1": "exam02_1",
    "Exam03-1": "exam03_1",
    "Exam03-2": "exam03_2",
    "Exam04-1": "exam04_1",
    "Exam04-2": "exam04_2",
    "Exam05-1": "exam05_1",
    "Exam05-2": "exam05_2",
    "Exam05-3": "exam05_3",
}


class MainForm(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("图像处理综合实验平台 —— 2.1.2 窗体与菜单-1")
        self.geometry("980x620")
        self.minsize(820, 520)
        self.configure(bg=C_BODY)

        # 弹出的下拉菜单要一直保存引用, 防止被垃圾回收后消失
        self._popup_menu = None
        self._open_button = None

        self._build_header()     # 标题区
        self._build_menubar()    # 主菜单栏(仿讲义样式)
        self._build_body()       # 中部内容区 + 右侧提示框
        self._build_footer()     # 底部要点 + 状态栏

    # ================= 界面搭建 =================
    def _build_header(self):
        """左上角蓝色标题框 + 右上角黄色圆角标签 + 绿色标题文本框"""
        header = tk.Frame(self, bg=C_BODY)
        header.pack(fill="x", padx=12, pady=(12, 4))

        # 左上角标题框
        title_box = tk.Label(header, text="  2.1.2 窗体与菜单-1  ",
                             bg=C_TITLE, fg="#0B3D91",
                             font=("Microsoft YaHei", 13, "bold"))
        title_box.pack(side="left")

        # 右上角黄色标签(近似圆角: 用高亮框模拟)
        tag = tk.Label(header, text="  1) 主窗体菜单设计  ",
                       bg=C_YELLOW, fg="#4A2E00",
                       font=("Microsoft YaHei", 11, "bold"),
                       highlightthickness=1, highlightbackground="#E6B800",
                       padx=4, pady=2)
        tag.pack(side="right")

        # 居中绿色标题
        title_text = tk.Label(header, text="主窗体菜单内容、样式",
                              bg=C_BODY, fg=C_GREEN,
                              font=("Microsoft YaHei", 14, "bold"))
        title_text.pack(side="left", padx=(16, 0))

    def _build_menubar(self):
        """主菜单栏: 一行蓝色按钮, 点击弹出下拉菜单"""
        bar = tk.Frame(self, bg=C_BLUE)
        bar.pack(fill="x", padx=12, pady=4)

        definitions = [
            ("文件",   self._menu_file),
            ("第2章",  self._menu_ch2),
            ("第3章",  self._menu_ch3),
            ("第4章",  self._menu_ch4),
            ("第5章",  self._menu_ch5),
            ("……",    self._menu_placeholder),
            ("帮助",   self._menu_help),
        ]
        for text, builder in definitions:
            btn = tk.Button(bar, text=text, font=("Microsoft YaHei", 11),
                            fg=C_WHITE, bg=C_BLUE,
                            activeforeground=C_WHITE, activebackground=C_BLUE_D,
                            bd=0, highlightthickness=0,
                            cursor="hand2", padx=16, pady=4)
            btn.configure(command=lambda b=builder, btn=btn: self._open_menu(btn, b))
            btn.pack(side="left", fill="y")

    def _build_body(self):
        """中部: 左侧运行信息 + 右下角蓝色提示框"""
        body = tk.Frame(self, bg=C_BODY)
        body.pack(fill="both", expand=True, padx=12, pady=6)

        # 左侧: 内容占位区(主窗体客户区, 未来各示例的运行区域)
        left = tk.Frame(body, bg="#F4F7FB", highlightthickness=1,
                        highlightbackground="#CBD6E4")
        left.pack(side="left", fill="both", expand=True)

        self.action_var = tk.StringVar(
            value="欢迎使用图像处理综合实验平台\n\n"
                  "请通过上方主菜单选择要运行的功能或示例。")
        tk.Label(left, textvariable=self.action_var,
                 bg="#F4F7FB", fg="#33506E",
                 font=("Microsoft YaHei", 12),
                 justify="left", anchor="nw", padx=24, pady=20).pack(
                     fill="both", expand=True)

        # 右下角蓝色提示框
        right = tk.Frame(body, bg=C_BLUE, padx=10, pady=10)
        right.pack(side="right", fill="y", padx=(10, 0))
        tk.Label(right, text="解决应用程序\n界面问题",
                 bg=C_BLUE, fg=C_WHITE,
                 font=("Microsoft YaHei", 13, "bold"),
                 justify="center").pack()

    def _build_footer(self):
        """底部要点(绿色勾选框) + 状态栏"""
        footer = tk.Frame(self, bg=C_BODY)
        footer.pack(fill="x", padx=12)

        tk.Label(footer,
                 text="通过主窗体菜单，将本课程主要学习内容联系起来",
                 bg=C_BODY, fg=C_GREEN,
                 font=("Microsoft YaHei", 10)).pack(anchor="w")
        tk.Label(footer,
                 text="掌握大规模 python 程序设计\"模块\"的应用(引用)",
                 bg=C_BODY, fg=C_GREEN,
                 font=("Microsoft YaHei", 10)).pack(anchor="w")

        self.status_var = tk.StringVar(value="就绪")
        status = tk.Label(self, textvariable=self.status_var, anchor="w",
                          bg="#E9EEF5", fg="#5A6B7B",
                          font=("Microsoft YaHei", 9), padx=8)
        status.pack(fill="x", side="bottom")

    # ================= 下拉菜单内容 =================
    def _menu_file(self, menu):
        menu.add_command(label="打开",    command=self._cmd_open)
        menu.add_command(label="保存",    command=self._cmd_save)
        menu.add_separator()
        menu.add_command(label="Exit",    command=self.destroy)

    def _menu_ch2(self, menu):
        menu.add_command(label="图像处理基础",
                         command=self._func("图像处理基础", "ch2_basics"))
        # 弹出式窗体: 单独弹出一个独立窗口来演示
        menu.add_command(label="弹出式窗体", command=self._cmd_popup)
        menu.add_separator()
        menu.add_command(label="单图像显示（OpenCV）", command=show_single_image_cv2)
        menu.add_command(label="单图像显示（Tkinter）", command=show_single_image_tkinter)
        menu.add_command(label="多图像显示（OpenCV）", command=show_multi_images_cv2)
        menu.add_command(label="多图像显示（Tkinter）", command=show_multi_images_tkinter)
        menu.add_separator()
        menu.add_command(label="Exam02-1",
                         command=self._exam("Exam02-1", "图像处理基础"))
        menu.add_command(label="…", state="disabled")

    def _menu_ch3(self, menu):
        menu.add_command(label="边缘检测",
                         command=self._func("边缘检测", "ch3_edge_detect"))
        menu.add_command(label="轮廓检测",
                         command=self._func("轮廓检测", "ch3_contour_detect"))
        menu.add_separator()
        menu.add_command(label="Exam03-1",
                         command=self._exam("Exam03-1", "边缘检测"))
        menu.add_command(label="Exam03-2",
                         command=self._exam("Exam03-2", "轮廓检测"))
        menu.add_command(label="…", state="disabled")

    def _menu_ch4(self, menu):
        menu.add_command(label="特征检测",
                         command=self._func("特征检测", "ch4_feature_detect"))
        menu.add_command(label="人脸检测",
                         command=self._func("人脸检测", "ch4_face_detect"))
        menu.add_separator()
        menu.add_command(label="Exam04-1",
                         command=self._exam("Exam04-1", "特征检测"))
        menu.add_command(label="Exam04-2",
                         command=self._exam("Exam04-2", "人脸检测"))
        menu.add_command(label="…", state="disabled")

    def _menu_ch5(self, menu):
        menu.add_command(label="图像分割",
                         command=self._func("图像分割", "ch5_segmentation"))
        menu.add_separator()
        menu.add_command(label="Exam05-1",
                         command=self._exam("Exam05-1", "图像分割"))
        menu.add_command(label="Exam05-2",
                         command=self._exam("Exam05-2", "图像分割"))
        menu.add_command(label="Exam05-3",
                         command=self._exam("Exam05-3", "图像分割"))
        menu.add_command(label="…", state="disabled")

    def _menu_placeholder(self, menu):
        menu.add_command(label="(空白占位菜单)", state="disabled")

    def _menu_help(self, menu):
        menu.add_command(label="About", command=self._cmd_about)
        menu.add_command(label="Help",  command=self._cmd_help)

    # ================= 菜单弹出与命令 =================
    def _open_menu(self, button, builder):
        """在按钮正下方弹出下拉菜单(仿讲义蓝色主菜单条)"""
        menu = tk.Menu(self, tearoff=0,
                       bg=C_MENU_BG, fg=C_MENU_FG,
                       activebackground=C_BLUE, activeforeground=C_WHITE,
                       bd=1, relief="solid", font=("Microsoft YaHei", 10))
        builder(menu)

        self._popup_menu = menu
        x = button.winfo_rootx()
        y = button.winfo_rooty() + button.winfo_height()
        try:
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    # ---- 菜单项命令 ----
    def _cmd_open(self):
        path = filedialog.askopenfilename(
            title="打开图像文件",
            filetypes=[("图像文件", "*.png *.jpg *.jpeg *.bmp *.gif"),
                       ("所有文件", "*.*")])
        if path:
            self._show_action("文件 → 打开", f"已选择图像:\n{path}\n(此处可接入图像读取/显示模块)")

    def _cmd_save(self):
        self._show_action("文件 → 保存", "保存功能已就绪\n(此处可写入处理结果文件)")

    def _cmd_popup(self):
        """弹出式窗体: 演示在主窗体之上弹出一个独立小窗体"""
        top = tk.Toplevel(self)
        top.title("弹出式窗体示例")
        top.geometry("320x160+{0}+{1}".format(
            self.winfo_rootx() + 160, self.winfo_rooty() + 160))
        top.configure(bg=C_YELLOW)
        tk.Label(top, text="这是一个弹出式窗体", bg=C_YELLOW, fg="#4A2E00",
                 font=("Microsoft YaHei", 12, "bold")).pack(pady=24)
        tk.Button(top, text="关闭", bg=C_BLUE, fg=C_WHITE,
                  command=top.destroy).pack()

    def _exam(self, exam_no, topic):
        """点击某个 Exam 示例项: 演示"模块引用/集成"的写法"""
        def run():
            module = EXAM_MAP[exam_no]
            self._show_action(
                exam_no,
                f"模块: {module}\n功能: {topic}\n\n"
                "在实际项目中, 这里可写成:\n"
                f"    from {module} import run\n"
                f"    run(self)        # 把独立示例嵌入主窗体\n\n"
                f"{exam_no} 模块被主窗体菜单成功引用。")
        return run

    def _func(self, name, module_hint):
        def run():
            self._show_action(name, f"功能: {name}\n对应内部模块: {module_hint}\n\n该菜单项已绑定到具体处理函数。")
        return run

    def _cmd_about(self):
        messagebox.showinfo("About",
                            "图像处理综合实验平台 v1.0\n"
                            "Python + tkinter 主窗体菜单演示")

    def _cmd_help(self):
        self._show_action("帮助", "请按各章菜单选择要运行的示例程序。\n"
                                  "菜单结构:\n"
                                  "文件 | 第2章 | 第3章 | 第4章 | 第5章 | …… | 帮助")

    # ---------------- 工具方法 ----------------
    def _show_action(self, title, detail):
        """把当前选中的菜单项写到左侧内容区并刷新状态栏"""
        self.action_var.set(f"{title}\n\n{detail}")
        self.status_var.set(f"当前菜单: {title}")


# ---------------- 对照: 系统原生菜单写法 ----------------
# 若不需要自定义蓝色菜单条, 用下面代码即可得到最标准的 tkinter 主窗体菜单:
#
#     menubar = tk.Menu(root)
#     file_menu = tk.Menu(menubar, tearoff=0)
#     file_menu.add_command(label="打开", command=...)
#     file_menu.add_separator()
#     file_menu.add_command(label="Exit", command=root.destroy)
#     menubar.add_cascade(label="文件", menu=file_menu)
#     ...  # 第2章~第5章、帮助 依此类推
#     root.config(menu=menubar)


if __name__ == "__main__":
    app = MainForm()
    app.mainloop()
