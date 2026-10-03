"""Gradio 简单示例：网页版 Canny 边缘检测（输入图片 -> 输出边缘图）"""
import cv2
import gradio as gr
import numpy as np


def canny_edges(image: np.ndarray, low: int, high: int):
    """返回两个值：边缘图、统计信息文本（对应 outputs 里的两个控件）"""
    if image is None:
        return None, "请先上传图片"
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)  # 先转灰度图
    edges = cv2.Canny(gray, low, high)              # Canny 边缘检测
    edge_pixels = int(np.count_nonzero(edges))      # 非零像素 = 检出的边缘点
    total = edges.size
    info = (
        f"图像尺寸: {edges.shape[1]} x {edges.shape[0]}\n"
        f"低阈值/高阈值: {low} / {high}\n"
        f"边缘像素数: {edge_pixels}（占 {edge_pixels / total:.2%}）"
    )
    return edges, info


demo = gr.Interface(
    fn=canny_edges,
    inputs=[
        gr.Image(type="numpy", label="输入图片"),
        gr.Slider(0, 300, value=50, label="低阈值"),
        gr.Slider(0, 300, value=150, label="高阈值"),
    ],
    outputs=[
        gr.Image(label="边缘检测结果"),
        gr.Textbox(label="统计信息", lines=4),
    ],
    title="CV 作业演示：Canny 边缘检测",
)

if __name__ == "__main__":
    demo.launch(inbrowser=True)  # 启动后自动打开浏览器
