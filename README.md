# CV-basic

计算机视觉基础课程作业项目 - 图像处理综合实验平台

## 📋 项目简介

本项目是计算机视觉（Computer Vision）基础课程的作业集合，使用 Python + OpenCV + Tkinter 实现一个功能完整的**图像处理综合实验平台**。涵盖图像处理、数字水印、图像加密等多个核心知识点。

## 📂 项目结构

```
CV-basic/
├── CV01/                           # 第一次作业：颜色识别
│   ├── recognize_color.py         # 提取图像指定坐标的 RGB 值和十六进制色值
│   └── image1.png ~ image10.png   # 测试图片（10 张）
│
├── CV02/                           # 第二次作业：图像显示与处理平台
│   ├── tkinter_main_menu.py       # 🎯 主程序入口（完整的综合实验平台）
│   ├── show_single_image.py       # 单图像显示（支持 OpenCV 和 Tkinter 两种方式）
│   ├── show_multi_images.py       # 多图像显示（左一右二的布局）
│   ├── test.py                    # Tkinter 菜单简单示例
│   ├── mycode/                    # 内部模块目录
│   │   ├── image_move.py          # 图片移动演示
│   │   ├── watermarked_analyse.py # 数字水印的嵌入/提取
│   │   └── xor_image_encrypt.py   # 图片异或加密解密
│   ├── images/                    # 图片资源目录
│   ├── text/                      # 文本资源目录
│   └── 计算机视觉基础知识图谱.html # 知识图谱参考资料
│
├── CV03/                           # 第三次作业：高级水印处理
│   ├── watermark_color_text.py    # 把英文文章藏入彩色图片（LSB 最低有效位）
│   ├── images/                    # 图片资源
│   └── text/                      # 文本资源
│
├── requirements.txt               # 项目依赖
└── README.md                      # 项目说明
```

## 🎯 功能概览

### CV01 - 颜色识别
- 批量读取图片并获取指定坐标的 **RGB 值**和**十六进制色值**
- 利用 Pillow 库进行图像处理
- 支持相对路径，可在任意目录下运行

### CV02 - 图像显示与处理平台（核心实验）

**主程序：** `tkinter_main_menu.py` - 一个功能完整的图形界面实验平台

#### 文件菜单
- 打开图像文件
- 保存处理结果
- 退出程序

#### 第2章 - 基本工具及基础知识
1. **单图像显示**
   - OpenCV 实现（带标题栏支持中文文件名）
   - Tkinter 实现（更友好的 GUI）
   - 支持多种图片格式（PNG、JPG、BMP、GIF 等）
   - 自动等比缩放以适应窗口

2. **多图像显示**
   - 左一右二的布局（一次最多显示 3 张图）
   - OpenCV 版本和 Tkinter 版本
   - 支持中文文件名显示

3. **图片移动演示** (`mycode/image_move.py`)
   - 在窗口中点击时图像沿当前方向移动
   - 50 步后自动切换方向

4. **数字水印** (`mycode/watermarked_analyse.py`)
   - 完整演示：生成黑白水印 → 藏入最低有效位 → 提取验证
   - 添加水印：选择载体图片 + 水印来源
   - 提取水印：从含水印图片中还原

5. **图片异或加密解密** (`mycode/xor_image_encrypt.py`)
   - 加密：原图 XOR 密钥 = 加密图
   - 解密：加密图 XOR 密钥 = 原图（一次异或即可解密）
   - 结果保存在 `images/encrypt/` 目录

#### 第3、4、5章菜单
- 边缘检测、轮廓检测
- 特征检测、人脸检测
- 图像分割
- （对应的内部模块需按教学要求实现）

### CV03 - 高级水印处理
- **LSB 最低有效位隐写**：把英文文章藏入彩色图片
- 蓝色通道编码：每像素 1 位，整张图可存"像素总数"位
- 自动容量计算：可嵌入字符数 = (像素数 - 32) // 8
- 文件头：32 位记录文章总位数
- **必须用 BMP/PNG 等无损格式**（JPEG 有损压缩会丢失最低位）

## 🔧 技术栈

| 技术 | 用途 |
|------|------|
| **Python 3** | 编程语言 |
| **OpenCV (cv2)** | 计算机视觉库，图像读取/显示/处理 |
| **NumPy** | 数值计算，支持 LSB 位操作 |
| **Pillow (PIL)** | 图像处理，中文字体支持 |
| **Tkinter** | 图形用户界面框架 |

## 📦 环境配置

### 系统要求
- Python 3.7+
- Windows / macOS / Linux

### 依赖安装

```bash
# 克隆仓库
git clone https://github.com/halibote-bit/CV-basic.git
cd CV-basic

# 安装依赖
pip install -r requirements.txt
```

### 依赖详情

```
Pillow>=9.0.0          # 图像处理和中文字体支持
numpy>=1.21.0          # 数值计算和数组操作
opencv-python>=4.5.0   # OpenCV 计算机视觉库
```

## 🚀 快速开始

### 运行主程序（推荐）
```bash
cd CV02
python tkinter_main_menu.py
```
打开一个功能完整的图形界面，包含所有实验功能。

### 运行单个作业

**CV01 - 颜色识别**
```bash
cd CV01
python recognize_color.py
```
输出示例：
```
image1.png 坐标: (200, 300) RGB: (255, 128, 64) HEX: #FF8040
image2.png 坐标: (200, 300) RGB: (0, 200, 100) HEX: #00C864
...
```

**CV02 - 单图像显示**
```bash
cd CV02
python show_single_image.py  # 弹出文件对话框选择图片
```

**CV02 - 多图像显示**
```bash
cd CV02
python show_multi_images.py  # 弹出文件对话框选择多张图片
```

**CV03 - 文章水印嵌入**
```bash
cd CV03
python watermark_color_text.py          # 弹窗交互模式
python watermark_color_text.py --no-window  # 命令行模式
```

**作业 8.1 - 3DS 透视网格图**
```bash
python .\geometry_transform\ProjectionTransformation\hw8_1.py
# 读取同目录的 3DS.txt，显示并保存结果图及关键步骤说明
python .\geometry_transform\ProjectionTransformation\hw8_1.py --no-window
# 不弹窗，只保存 3DS_perspective.png 和 3DS_perspective_steps.txt
```
需要从世界坐标系交互查看模型时，浏览器打开
`geometry_transform/ProjectionTransformation/3DS_world_view.html`，点击“选择 3DS.txt”
载入同目录的数据文件。左键拖动可旋转，滚轮缩放，右键拖动平移。

## 💡 核心知识点

### 1. 图像 I/O 和显示
- OpenCV 的 `cv2.imread()` / `cv2.imshow()`
- Tkinter 的 `PhotoImage` 动态加载
- 中文文件名兼容处理

### 2. 数字水印 (LSB - Least Significant Bit)
- 最低有效位隐写原理
- 容量计算与自适应编码
- 无损图片格式的选择

### 3. 图像加密
- 异或运算的加密解密性质
- 对称密钥加密

### 4. GUI 编程
- Tkinter 菜单、文件对话框、消息框
- OpenCV 窗口管理
- 两种 GUI 框架的对比与结合

### 5. 图像处理技巧
- 等比缩放保持宽高比
- 通道分离与合并
- NumPy 数组高效操作

## 📝 作业说明表

| 作业 | 文件 | 功能 | 关键技术 |
|-----|------|------|--------|
| CV01 | `recognize_color.py` | RGB 色值提取 | Pillow、坐标获取 |
| CV02 | `tkinter_main_menu.py` | 综合实验平台 | Tkinter、OpenCV、GUI 架构 |
| CV02 | `show_single_image.py` | 单/多图显示 | 等比缩放、中文支持 |
| CV02 | `mycode/watermarked_analyse.py` | 数字水印 | LSB、NumPy 位操作 |
| CV02 | `mycode/xor_image_encrypt.py` | 图片加密解密 | XOR 对称加密 |
| CV03 | `watermark_color_text.py` | 文章隐写 | LSB、头部编码、无损格式 |
| 作业 8.1 | `hw8_1.py` | 3DS 网格透视投影 | NumPy、OpenCV |

## ⚠️ 注意事项

1. **中文路径支持**
   - Windows 系统中文路径已做特殊处理（`safe_cv2_read()` 函数）
   - 建议用英文文件名以提高兼容性

2. **图片格式选择**
   - 水印嵌入必须使用 **BMP/PNG 等无损格式**
   - JPEG 会丢失最低位导致水印损坏

3. **字体支持**
   - Windows 自动查找中文字体（msyh.ttc / simhei.ttf 等）
   - 其他系统可自定义字体路径

4. **容量限制**
   - LSB 隐写容量 = (像素数 - 32) ÷ 8 字符
   - 文章必须是纯 ASCII 文本（不支持中文）

## 📚 参考资料

- 项目包含 `CV02/计算机视觉基础知识图谱.html` 知识图谱
- OpenCV 官方文档：https://docs.opencv.org/
- Tkinter 官方文档：https://docs.python.org/3/library/tkinter.html

## 👤 作者

halibote-bit

## 📄 许可证

MIT

## 📞 反馈与贡献

欢迎提交 Issue 或 Pull Request 改进项目！

---

**最后更新：** 2026-09-16
