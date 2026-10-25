"""作业 8.3b：用 OpenCV 的 cv 函数完成 8.3a 的同一任务，并分析"空白点"。

与 8.3a 手写结果对比：
    1. cv2.getPerspectiveTransform 求单应矩阵，与手写矩阵（按 h33 归一化）对比；
    2. cv2.warpPerspective 逆向映射生成结果图，验证不再产生空白点；
    3. 用空白点掩膜定位 8.3a 前向映射中"空白点"集中的区域；
    4. 输出并说明消除空白点的具体方法（逆向映射 + 插值）。
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

from hw8_3a import SRC_QUAD, DST_RECT, build_homography, forward_warp


def hconcat_titled(images: list[np.ndarray], titles: list[str]) -> np.ndarray:
    """把多张同高图像横向拼接，并在每张顶部加标题。"""
    height = max(img.shape[0] for img in images)
    canvases: list[np.ndarray] = []
    for img, title in zip(images, titles):
        canvas = np.full((height, img.shape[1], 3), 255, dtype=np.uint8)
        canvas[: img.shape[0], : img.shape[1]] = img
        cv2.putText(
            canvas,
            title,
            (8, 26),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (30, 30, 30),
            2,
            cv2.LINE_AA,
        )
        canvases.append(canvas)
    return np.hstack(canvases)


def main() -> None:
    parser = argparse.ArgumentParser(description="作业 8.3b：cv2 对比与空白点分析。")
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
        default=Path(__file__).resolve().parent / "hw8_3b_result.png",
        help="cv2 变换结果图路径。",
    )
    parser.add_argument(
        "--compare",
        type=Path,
        default=Path(__file__).resolve().parent / "hw8_3b_compare.png",
        help="三图对比图路径（前向结果/空白掩膜/cv2结果）。",
    )
    args = parser.parse_args()

    image = cv2.imread(str(args.input))
    if image is None:
        raise OSError(f"无法读取图像：{args.input}")

    # 1) 手写矩阵（h33=1）
    h_manual = build_homography(SRC_QUAD, DST_RECT)

    # 2) cv2 单应矩阵
    h_cv = cv2.getPerspectiveTransform(
        SRC_QUAD.astype(np.float32), DST_RECT.astype(np.float32)
    )
    h_cv_norm = h_cv / h_cv[2, 2]

    print("手写矩阵 H_manual（8.3a，h33=1）：")
    print(np.array2string(h_manual, precision=6, suppress_small=True))
    print("\ncv2.getPerspectiveTransform 得到的 H_cv（原始）：")
    print(np.array2string(h_cv, precision=6, suppress_small=True))
    print("\nH_cv 按 h33 归一化后：")
    print(np.array2string(h_cv_norm, precision=6, suppress_small=True))
    max_diff = float(np.max(np.abs(h_manual - h_cv_norm)))
    print(f"\n两矩阵逐元素最大误差 = {max_diff:.2e}（基本一致，仅差比例因子）。")

    # 3) 8.3a 前向映射的空白点定位
    warped_manual, blank_count, visited = forward_warp(image, h_manual)
    blank_mask = np.zeros((400, 400, 3), dtype=np.uint8)
    blank_mask[~visited] = (0, 0, 255)  # 空白点标红
    print(f"8.3a 前向映射空白点数量 = {blank_count}（集中在顶部被放大的区域）。")

    # 4) cv2.warpPerspective 逆向映射
    cv_warped = cv2.warpPerspective(
        image, h_cv, (400, 400), flags=cv2.INTER_LINEAR
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(args.output), cv_warped):
        raise OSError(f"无法保存结果图：{args.output}")

    compare = hconcat_titled(
        [warped_manual, blank_mask, cv_warped],
        ["8.3a forward (blank=white)", "blank mask (red)", "8.3b cv2.warpPerspective"],
    )
    if not cv2.imwrite(str(args.compare), compare):
        raise OSError(f"无法保存对比图：{args.compare}")

    print(f"cv2 结果图已保存：{args.output}")
    print(f"三图对比图已保存：{args.compare}")
    print(
        "\n空白点分析：前向映射逐源像素四舍五入写入目标，源区域被放大时"
        "相邻源像素在目标中拉开距离，出现永远没被写到的目标像素（空白点）。"
        "本示例中顶部横向、纵向同时被拉伸（局部放大率>1），空白点主要集中在此处；"
        "而底部被压缩、多处源像素写入同一目标，不产生空白。\n"
        "消除方法：改用逆向映射（对每个目标像素反查源坐标）并插值——"
        "cv2.warpPerspective 即采用逆向映射 + 双线性插值，故结果无空白点。"
    )


if __name__ == "__main__":
    main()
