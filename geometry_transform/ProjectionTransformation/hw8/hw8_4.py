"""作业 8.4：鸟瞰图（逆透视映射 IPM）变换——把红线内的白色地砖区块矫正为矩形。

方法原理（与 8.3a 的主要区别见脚本末尾说明）：
    1. 读取 附图8.4.jpg；
    2. 用红色掩膜自动检测红线的四边形角点（inRange -> 形态学 -> 最大轮廓 -> 多边形近似）；
    3. 把 4 个角点按 [左上, 右上, 右下, 左下] 排序；
    4. 由四边形两条对边的平均长度确定目标矩形的宽、高（x、y 方向等比例，保持真实长宽比）；
    5. cv2.getPerspectiveTransform 求单应矩阵，cv2.warpPerspective 生成鸟瞰图。
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

RED_LOW_1 = (0, 60, 60)
RED_HIGH_1 = (10, 255, 255)
RED_LOW_2 = (170, 60, 60)
RED_HIGH_2 = (180, 255, 255)


def imread_unicode(path: Path) -> np.ndarray:
    """用 np.fromfile 读取中文路径的图片，规避 cv2.imread 对非 ASCII 路径不支持的问题。"""
    data = np.fromfile(str(path), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        raise OSError(f"无法读取图像：{path}")
    return image


def order_points(pts: np.ndarray) -> np.ndarray:
    """把任意凸四边形 4 个角点排序为 [左上, 右上, 右下, 左下]。"""
    pts = np.array(pts, dtype=np.float64).reshape(-1, 2)
    centroid = pts.mean(axis=0)
    angle = np.arctan2(pts[:, 1] - centroid[1], pts[:, 0] - centroid[0])
    pts = pts[np.argsort(angle)]  # 逆时针环形顺序
    start = int(np.argmin(pts[:, 0] + pts[:, 1]))
    pts = np.roll(pts, -start, axis=0)
    if pts[1, 0] < pts[0, 0]:  # 保证从左上开始按顺时针 [TL,TR,BR,BL]
        pts = pts[[0, 3, 2, 1]]
    return pts


def detect_red_quad(image: np.ndarray) -> np.ndarray:
    """从红色掩膜中检测面积最大的四边形，返回 4 个角点（无序）。"""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask1 = cv2.inRange(hsv, RED_LOW_1, RED_HIGH_1)
    mask2 = cv2.inRange(hsv, RED_LOW_2, RED_HIGH_2)
    mask = cv2.bitwise_or(mask1, mask2)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=3)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError("未检测到红色区域。")
    largest = max(contours, key=cv2.contourArea)
    perimeter = cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, 0.02 * perimeter, True)
    if approx.shape[0] != 4:
        raise ValueError(f"检测到的红色轮廓不是四边形（顶点数 {approx.shape[0]}）。")
    return approx.reshape(-1, 2).astype(np.float64)


def draw_quad(image: np.ndarray, quad: np.ndarray) -> np.ndarray:
    """在图像上画出四边形角点与边线。"""
    out = image.copy()
    pts = np.round(quad).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(out, [pts], True, (0, 0, 255), 8)
    for idx, p in enumerate(pts):
        cv2.circle(out, tuple(p[0]), 18, (0, 0, 255), -1)
        cv2.putText(out, str(idx + 1), (p[0][0] + 20, p[0][1] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 255), 6, cv2.LINE_AA)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="作业 8.4：鸟瞰图/IPM 地砖矫正。")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().parent / "附图8.4.jpg",
        help="输入图像（默认：同目录的 附图8.4.jpg）。",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "hw8_4_birdview.png",
        help="鸟瞰图输出路径。",
    )
    parser.add_argument(
        "--compare",
        type=Path,
        default=Path(__file__).resolve().parent / "hw8_4_compare.png",
        help="原图标注 + 鸟瞰图对比图输出路径。",
    )
    args = parser.parse_args()

    image = imread_unicode(args.input)
    print(f"步骤 1：读取 {args.input}，尺寸 {image.shape[1]}x{image.shape[0]}。")

    quad_raw = detect_red_quad(image)
    quad = order_points(quad_raw)
    tl, tr, br, bl = quad
    print("步骤 2：自动检测到红线四边形角点（左上/右上/右下/左下）：")
    print(np.array2string(quad, precision=1, suppress_small=True))

    width = int(round((np.linalg.norm(tl - tr) + np.linalg.norm(bl - br)) / 2))
    height = int(round((np.linalg.norm(tl - bl) + np.linalg.norm(tr - br)) / 2))
    print(f"步骤 3：由对边平均长度确定目标矩形 {width}x{height}（x、y 方向等比例）。")

    dst = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
        dtype=np.float32,
    )
    h_matrix = cv2.getPerspectiveTransform(quad.astype(np.float32), dst)
    print("步骤 4：单应矩阵 H（鸟瞰图变换）：")
    print(np.array2string(h_matrix, precision=6, suppress_small=True))

    birdview = cv2.warpPerspective(image, h_matrix, (width, height), flags=cv2.INTER_LINEAR)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(args.output), birdview):
        raise OSError(f"无法保存鸟瞰图：{args.output}")
    print(f"步骤 5：鸟瞰图已保存：{args.output}")

    # 对比图：原图（缩小并标注角点）+ 鸟瞰图
    scale = 1200 / image.shape[1]
    small = cv2.resize(image, (1200, int(round(image.shape[0] * scale))))
    small_quad = quad * scale
    annotated = draw_quad(small, small_quad)
    target_height = annotated.shape[0]
    bird_small = cv2.resize(
        birdview, (int(round(width * target_height / height)), target_height)
    )
    compare = np.hstack([annotated, bird_small])
    if not cv2.imwrite(str(args.compare), compare):
        raise OSError(f"无法保存对比图：{args.compare}")
    print(f"对比图已保存：{args.compare}")

    print(
        "\n鸟瞰图原理：假设地砖为地面平面，地面上的点与图像像素之间满足平面单应关系。"
        "用红线四边形 4 角点 -> 目标矩形 4 角点求单应矩阵 H，再对每个目标像素逆向映射回原图插值，"
        "即把斜视视角的地面区域 '扶正' 为俯视（鸟瞰）视角。\n"
        "与 8.3a 的主要区别：8.3a 是通用的任意四点 2D 变换（前向映射、逐像素赋值、会产生空白点）；"
        "8.4 面向地面平面做专门的逆透视映射（IPM），用 OpenCV 逆向映射 + 插值，结果无空白点，"
        "且目标矩形按对边平均长度设定以保持 x、y 等比例。"
    )


if __name__ == "__main__":
    main()
