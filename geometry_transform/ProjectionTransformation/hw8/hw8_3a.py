"""作业 8.3a：手写"任意四点 2D 变换"（四点透视 / 单应变换）。

完全按题目流程图的步骤实现，不调用 OpenCV 的透视变换函数：
    1. 打开图形并显示，获得原图；
    2. 确定 4 对坐标点：ptA = 矩形四角，ptB = 原图中点击/选定的四点；
    3. 建立求解变换系数的矩阵 G（8x8）；
    4. 建立求解变换系数的向量 B（8x1）；
    5. 求解线性方程组 G·K = B 得到 8 个单应系数；
    6. 新建目标像素数组；
    7. 前向映射：逐源像素计算目标坐标 (xb, yb)，判定 w>0 且落在范围内；
    8. 赋值并显示/保存结果，统计"空白点"。
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence, Tuple

import cv2
import numpy as np

# 原图中选定的四点（ptB，一个"上窄下宽"的梯形，模拟拍摄时的梯形畸变），
# 与矩形四角（ptA）一一对应。
SRC_QUAD: np.ndarray = np.array(
    [[40, 20], [360, 20], [399, 399], [0, 399]], dtype=np.float64
)
# 目标矩形四角（ptA）：左上、右上、右下、左下
DST_RECT: np.ndarray = np.array(
    [[0, 0], [399, 0], [399, 399], [0, 399]], dtype=np.float64
)


def build_homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    """由 4 对对应点手写求解 3x3 单应矩阵 H（h33 归一化为 1）。

    对每对点 (x, y) -> (X, Y)，透视公式为
        X = (h11*x + h12*y + h13) / (h31*x + h32*y + 1)
        Y = (h21*x + h22*y + h23) / (h31*x + h32*y + 1)
    移项整理得到关于 8 个未知量 [h11,h12,h13,h21,h22,h23,h31,h32] 的两个线性方程，
    4 对点共 8 个方程，构成 G·K = B。
    """
    g_rows: list = []
    b_rows: list = []
    for (x, y), (X, Y) in zip(src, dst):
        g_rows.append([x, y, 1.0, 0.0, 0.0, 0.0, -X * x, -X * y])
        g_rows.append([0.0, 0.0, 0.0, x, y, 1.0, -Y * x, -Y * y])
        b_rows.append(X)
        b_rows.append(Y)

    g_matrix = np.array(g_rows, dtype=np.float64)
    b_vector = np.array(b_rows, dtype=np.float64)
    k = np.linalg.solve(g_matrix, b_vector)

    h_matrix = np.array(
        [
            [k[0], k[1], k[2]],
            [k[3], k[4], k[5]],
            [k[6], k[7], 1.0],
        ],
        dtype=np.float64,
    )
    return h_matrix


def forward_warp(image: np.ndarray, h_matrix: np.ndarray) -> Tuple[np.ndarray, int, np.ndarray]:
    """前向映射：逐源像素计算目标坐标并赋值，统计空白点。

    空白点 = 输出图像中从未被任何源像素命中的像素。背景用白色填充以凸显空白点。
    """
    out_height, out_width = 400, 400
    warped = np.full((out_height, out_width, 3), 255, dtype=np.uint8)
    visited = np.zeros((out_height, out_width), dtype=bool)

    src_height, src_width = image.shape[:2]
    for ya in range(src_height):
        for xa in range(src_width):
            # [x'; y'; w'] = H · [xa; ya; 1]
            w_value = h_matrix[2, 0] * xa + h_matrix[2, 1] * ya + h_matrix[2, 2]
            if w_value <= 0:
                continue
            x_prime = h_matrix[0, 0] * xa + h_matrix[0, 1] * ya + h_matrix[0, 2]
            y_prime = h_matrix[1, 0] * xa + h_matrix[1, 1] * ya + h_matrix[1, 2]
            xb = int(round(x_prime / w_value))
            yb = int(round(y_prime / w_value))

            if 0 <= xb < out_width and 0 <= yb < out_height:
                warped[yb, xb] = image[ya, xa]
                visited[yb, xb] = True

    blank_count = int((~visited).sum())
    return warped, blank_count, visited


def main() -> None:
    parser = argparse.ArgumentParser(description="作业 8.3a：手写四点 2D 透视变换。")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().parents[2]
        / "AffineTransformation"
        / "lena.jpg",
        help="输入图像（默认：lena.jpg）。",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "hw8_3a_result.png",
        help="输出结果图路径。",
    )
    parser.add_argument(
        "--no-window",
        action="store_true",
        help="只保存图片，不弹出显示窗口。",
    )
    args = parser.parse_args()

    image = cv2.imread(str(args.input))
    if image is None:
        raise OSError(f"无法读取图像：{args.input}")

    print("步骤 1：打开图形并显示，获得原图（", image.shape, "）。")
    print("步骤 2：确定 4 对坐标点。")
    print("  ptB（原图四点）：")
    print(np.array2string(SRC_QUAD, precision=1, suppress_small=True))
    print("  ptA（矩形四角）：")
    print(np.array2string(DST_RECT, precision=1, suppress_small=True))

    print("步骤 3/4/5：建立 G、B 并解线性方程组 G·K = B 得到单应矩阵 H：")
    h_matrix = build_homography(SRC_QUAD, DST_RECT)
    print(np.array2string(h_matrix, precision=6, suppress_small=True))

    print("步骤 6/7/8：新建像素数组并前向映射（w>0 且在范围内才赋值）……")
    warped, blank_count, _ = forward_warp(image, h_matrix)
    print(f"结果：空白点数量 = {blank_count} 个（占输出像素 "
          f"{blank_count / (400 * 400) * 100:.2f}%）。")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(args.output), warped):
        raise OSError(f"无法保存结果图：{args.output}")
    print(f"已保存结果图：{args.output}")

    if not args.no_window:
        cv2.imshow("8.3a 手写四点透视（前向映射，白色=空白点）", warped)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
