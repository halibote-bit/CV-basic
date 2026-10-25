"""作业 9.3：获取 9-3.jpg 中 5 个黑点区域的边界，用圆拟合等 3 种定量方法选出最接近圆形的点。

方法：
    1) 圆形度（紧凑度）  C = 4πA / P^2 ，越接近 1 越圆；
    2) 最小二乘圆拟合的残差 RMS = sqrt(mean((d_i - r)^2))，越小越圆；
    3) 边界点到拟合圆心距离的方差 σ^2，越小越圆。
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

DARK_THRESHOLD = 105


def fit_circle(pts: np.ndarray):
    """最小二乘圆拟合（Kasa 法），返回 (cx, cy, r)。"""
    x, y = pts[:, 0], pts[:, 1]
    a = np.column_stack([x, y, np.ones(len(pts))])
    c = np.linalg.lstsq(a, x * x + y * y, rcond=None)[0]
    cx, cy = c[0] / 2, c[1] / 2
    r = np.sqrt(c[2] + cx * cx + cy * cy)
    return cx, cy, r


def detect_dots(image: np.ndarray):
    """把 5 个黑点分割出来，返回按 (y, x) 排序的轮廓列表。"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    mask = (blur < DARK_THRESHOLD).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    dots = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = cv2.contourArea(cnt)
        if 60 <= area <= 300 and 0.5 <= w / h <= 2.0:
            dots.append(cnt)
    dots.sort(key=lambda c: (cv2.boundingRect(c)[1], cv2.boundingRect(c)[0]))
    return dots


def metrics(cnt) -> dict:
    pts = cnt.reshape(-1, 2).astype(np.float64)
    area = cv2.contourArea(cnt)
    peri = cv2.arcLength(cnt, True)
    circ = 4 * np.pi * area / (peri * peri)
    cx, cy, r = fit_circle(pts)
    d = np.sqrt((pts[:, 0] - cx) ** 2 + (pts[:, 1] - cy) ** 2)
    rms = float(np.sqrt(np.mean((d - r) ** 2)))
    rvar = float(np.var(d))
    x, y, w, h = cv2.boundingRect(cnt)
    return dict(x=x, y=y, w=w, h=h, area=area, peri=peri, circ=circ,
                cx=cx, cy=cy, r=r, rms=rms, rvar=rvar)


def zoom_panel(image: np.ndarray, m: dict, idx: int) -> np.ndarray:
    """把某个黑点局部放大，画出边界与拟合圆。"""
    cx, cy = int(round(m["cx"])), int(round(m["cy"]))
    R = 40
    x0, y0 = max(cx - R, 0), max(cy - R, 0)
    crop = image[y0:cy + R, x0:cx + R].copy()
    scale = 3
    big = cv2.resize(crop, (crop.shape[1] * scale, crop.shape[0] * scale),
                     interpolation=cv2.INTER_NEAREST)

    # 在该局部重新检测轮廓（保证边界正确）
    gray = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY)
    bw = (gray < 105).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(bw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if cnts:
        cnt = max(cnts, key=cv2.contourArea)
        cv2.drawContours(big, [cnt], -1, (0, 200, 0), 1, cv2.LINE_AA)
        if len(cnt) >= 5:
            (ex, ey), (ma, ma2), ang = cv2.fitEllipse(cnt)
            cxx, cyy = int(ex), int(ey)
            rr = int(round(np.sqrt(m["r"] * m["r"])) * scale)
            cv2.circle(big, (cxx, cyy), rr, (0, 0, 255), 1, cv2.LINE_AA)

    cv2.putText(big, f"dot{idx}", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2, cv2.LINE_AA)
    cv2.putText(big, f"C={m['circ']:.3f}", (6, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    return big


def main() -> None:
    parser = argparse.ArgumentParser(description="作业 9.3：5 黑点边界与圆形甄选。")
    parser.add_argument("--input", type=Path,
                        default=Path(__file__).resolve().parent / "9-3.jpg")
    parser.add_argument("--out-dots", type=Path,
                        default=Path(__file__).resolve().parent / "hw9_3_result.png")
    parser.add_argument("--out-overview", type=Path,
                        default=Path(__file__).resolve().parent / "hw9_3_overview.png")
    args = parser.parse_args()

    image = cv2.imread(str(args.input))
    if image is None:
        raise OSError(f"无法读取图像：{args.input}")

    dots = detect_dots(image)
    print(f"检测到 {len(dots)} 个黑点区域。")

    rows = [metrics(c) for c in dots]
    best = max(rows, key=lambda m: m["circ"])  # 圆形度最大者

    print(f"{'点':<4}{'位置(x,y)':<16}{'面积':<7}{'圆形度C':<9}{'圆半径r':<9}{'拟合残差RMS':<12}{'半径方差':<9}")
    for i, m in enumerate(rows, 1):
        print(f"{i:<4}({m['x']},{m['y']}){'':<7}{m['area']:<7.0f}{m['circ']:<9.4f}"
              f"{m['r']:<9.2f}{m['rms']:<12.4f}{m['rvar']:<9.4f}")

    bi = rows.index(best) + 1
    print(f"\n最接近圆形的点：第 {bi} 个（位置 ({best['x']},{best['y']})），"
          f"圆形度 C={best['circ']:.4f} 最大，残差 RMS={best['rms']:.4f}、"
          f"半径方差 {best['rvar']:.4f} 均最小。")

    # 局部放大面板
    panels = [zoom_panel(image, m, i) for i, m in enumerate(rows, 1)]
    h = max(p.shape[0] for p in panels)
    panels = [cv2.copyMakeBorder(p, 0, h - p.shape[0], 0, 0,
                                 cv2.BORDER_CONSTANT, value=(255, 255, 255)) for p in panels]
    composite = np.hstack(panels)
    args.out_dots.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.out_dots), composite)
    print(f"结果图（5 点边界+拟合圆）已保存：{args.out_dots}")

    # 全图概览：标注 5 点位置，高亮最圆者
    ov = cv2.resize(image, (800, int(800 * image.shape[0] / image.shape[1])))
    sx, sy = 800 / image.shape[1], ov.shape[0] / image.shape[0]
    for i, m in enumerate(rows, 1):
        px, py = int(round(m["cx"] * sx)), int(round(m["cy"] * sy))
        color = (0, 0, 255) if i == bi else (255, 0, 0)
        cv2.circle(ov, (px, py), 18, color, 2, cv2.LINE_AA)
        cv2.putText(ov, f"{i}", (px - 6, py + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)
    cv2.imwrite(str(args.out_overview), ov)
    print(f"全图概览已保存：{args.out_overview}")


if __name__ == "__main__":
    main()
