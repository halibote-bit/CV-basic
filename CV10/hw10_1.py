"""作业 10.2：10×10 图像（16 级灰度）的直方图统计与直方图均衡化。

题目数据：题图 10.1 右侧表格，10×10 像素、16 级灰度（0~15）。
本程序完成：
  1) 统计并绘制原始直方图；
  2) 直方图均衡化的全部中间结果（nk、p(nk)、累积 s_k、映射关系）；
  3) 输出均衡化后的直方图与修改后的 10×10 像素矩阵。

输出文件（与脚本同目录）：
  hw10_2a_hist.png     原始直方图
  hw10_2b_eq_hist.png  均衡化后的直方图
  hw10_2b_table.png    均衡化中间结果表
  hw10_3_matrix.png    均衡化后的 10×10 像素矩阵
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# 题 10.2 右图：10×10 像素的 16 级灰度值（0~15）
MATRIX = [
    [1, 2, 9, 12, 13, 12, 14, 14, 15, 15],
    [3, 9, 13, 13, 13, 14, 15, 15, 11, 8],
    [6, 11, 13, 14, 15, 13, 10, 6, 5, 3],
    [10, 14, 13, 14, 11, 3, 1, 0, 0, 0],
    [11, 13, 14, 11, 2, 0, 3, 9, 7, 5],
    [13, 15, 13, 9, 2, 7, 10, 14, 14, 12],
    [13, 12, 11, 2, 5, 10, 14, 14, 13, 14],
    [13, 14, 9, 0, 9, 12, 14, 15, 15, 15],
    [14, 10, 9, 1, 9, 14, 15, 15, 15, 14],
    [13, 11, 7, 0, 4, 14, 15, 15, 14, 13],
]
LEVELS = 16  # 16 级灰度（0~15）

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]


def zh_font(size: int) -> ImageFont.FreeTypeFont:
    """返回一个可用的中文字体。"""
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ---------------------------------------------------------------- 计算部分
def equalize_steps(img: np.ndarray):
    """直方图均衡化（教材标准步骤），返回全部中间结果。

    步骤：
      1) 统计各灰度级 nk，计算概率 p(nk)=nk/N；
      2) 求累积分布 s_k = sum_{j<=k} p(nj)；
      3) 映射到新灰度级 new_k = round((L-1)·s_k)，L=16；
      4) 按映射表逐像素替换。
    返回 (hist, prob, cdf, mapping, out)。
    """
    total = img.size                       # N = 100
    hist = np.bincount(img.ravel(), minlength=LEVELS).astype(np.int64)
    prob = hist / total                    # p(nk)
    cdf = np.cumsum(prob)                  # s_k
    # 四舍五入用纯整数运算，避免浮点误差：round(15·c/N) = (15c + N//2)//N
    mapping = np.array([((LEVELS - 1) * c + total // 2) // total
                        for c in np.cumsum(hist)], dtype=np.int64)
    out = mapping[img]                     # 步骤 4：查表替换
    return hist, prob, cdf, mapping, out


# ---------------------------------------------------------------- 绘图部分
def draw_hist_png(counts: np.ndarray, title: str, path: Path,
                  bar_color=(70, 120, 200)) -> None:
    """画 16 级灰度直方图（柱状图），标题/轴标签用中文。"""
    W, H = 660, 480
    left, right, top, bottom = 70, 20, 60, 50
    pw, ph = W - left - right, H - top - bottom
    canvas = np.full((H, W, 3), 255, np.uint8)

    vmax = int(counts.max())
    step = 1 if vmax <= 8 else (2 if vmax <= 16 else 5)
    yticks = list(range(0, vmax + 1, step))
    def py(v):  # 频数 -> 像素 y
        return top + ph - int(round(v / vmax * ph))

    # 坐标轴
    cv2.line(canvas, (left, top), (left, top + ph), (0, 0, 0), 2)
    cv2.line(canvas, (left, top + ph), (left + pw, top + ph), (0, 0, 0), 2)
    # 柱子
    bw = pw / LEVELS
    for k in range(LEVELS):
        x0 = int(left + k * bw) + 3
        x1 = int(left + (k + 1) * bw) - 3
        y0 = py(int(counts[k]))
        cv2.rectangle(canvas, (x0, y0), (x1, top + ph), bar_color, -1)
        cv2.rectangle(canvas, (x0, y0), (x1, top + ph), (0, 0, 0), 1)
        (tw, th), _ = cv2.getTextSize(str(int(counts[k])),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        cv2.putText(canvas, str(int(counts[k])),
                    ((x0 + x1 - tw) // 2, y0 - 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    # 刻度
    for k in range(LEVELS):
        x = int(left + (k + 0.5) * bw)
        cv2.line(canvas, (x, top + ph), (x, top + ph + 4), (0, 0, 0), 1)
        (tw, _), _ = cv2.getTextSize(str(k), cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
        cv2.putText(canvas, str(k), (x - tw // 2, top + ph + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
    for v in yticks:
        cv2.line(canvas, (left - 4, py(v)), (left, py(v)), (0, 0, 0), 1)
        (tw, _), _ = cv2.getTextSize(str(v), cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
        cv2.putText(canvas, str(v), (left - 8 - tw, py(v) + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)

    # 中文标题与轴标签（PIL）
    im = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    f_t, f_l = zh_font(24), zh_font(17)
    d.text((W // 2 - len(title) * 12, 16), title, font=f_t, fill=(0, 0, 0))
    d.text((W // 2 - 60, H - 34), "灰度级", font=f_l, fill=(0, 0, 0))
    d.text((8, top + ph // 2 - 12), "频数", font=f_l, fill=(0, 0, 0))
    cv2.imwrite(str(path), cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR))


def draw_eq_table_png(hist, prob, cdf, mapping, path: Path) -> None:
    """均衡化中间结果表：k | nk | p(nk) | s_k | 新灰度。"""
    cols = ["灰度级 k", "nk", "p(nk)", "累积 s_k", "新灰度"]
    W, H, row_h = 560, 66 + 26 * (LEVELS + 1), 26
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f = zh_font(15)
    xs = [10, 140, 250, 360, 470]
    # 表头
    for x, t in zip(xs, cols):
        d.text((x, 20), t, font=f, fill=(0, 0, 0))
    d.line((10, 48, W - 10, 48), fill=(0, 0, 0), width=2)
    for i in range(LEVELS):
        y = 48 + i * row_h + 6
        d.text((xs[0], y), f"{i}", font=f, fill=(0, 0, 0))
        d.text((xs[1], y), f"{hist[i]}", font=f, fill=(0, 0, 0))
        d.text((xs[2], y), f"{prob[i]:.2f}", font=f, fill=(0, 0, 0))
        d.text((xs[3], y), f"{cdf[i]:.2f}", font=f, fill=(0, 0, 0))
        d.text((xs[4], y), f"{mapping[i]}", font=f, fill=(200, 0, 0))
    for r in range(LEVELS + 2):
        y = 48 + r * row_h
        d.line((10, y, W - 10, y), fill=(180, 180, 180), width=1)
    im.save(path)


def draw_matrix_png(M, title: str, path: Path) -> None:
    """把 10×10 矩阵画成表格图。"""
    M = np.asarray(M)
    cell = 40
    canvas = np.full((cell * 10 + 2, cell * 10 + 2, 3), 255, np.uint8)
    for i in range(11):
        cv2.line(canvas, (i * cell, 0), (i * cell, cell * 10), (0, 0, 0), 1)
        cv2.line(canvas, (0, i * cell), (cell * 10, i * cell), (0, 0, 0), 1)
    for r in range(10):
        for c in range(10):
            v = int(M[r, c])
            (tw, th), _ = cv2.getTextSize(str(v), cv2.FONT_HERSHEY_SIMPLEX, 0.62, 2)
            cv2.putText(canvas, str(v),
                        (c * cell + (cell - tw) // 2, r * cell + (cell + th) // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 0, 0), 2, cv2.LINE_AA)
    H = canvas.shape[0] + 50
    im = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    out = Image.new("RGB", (canvas.shape[1] + 20, H), "white")
    out.paste(im, (10, 40))
    d = ImageDraw.Draw(out)
    d.text((out.width // 2 - len(title) * 11, 8), title, font=zh_font(20), fill=(0, 0, 0))
    out.save(path)


def main() -> None:
    parser = argparse.ArgumentParser(description="作业 10.2：直方图均衡化（10×10，16 级）。")
    parser.add_argument("--outdir", type=Path,
                        default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    outdir = args.outdir

    img = np.array(MATRIX, dtype=np.uint8)
    hist, prob, cdf, mapping, out = equalize_steps(img)

    # 中间结果打印
    print("k   nk   p(nk)  s_k    新灰度")
    for k in range(LEVELS):
        print(f"{k:<3d} {hist[k]:<4d} {prob[k]:<6.2f} {cdf[k]:<6.2f}  {mapping[k]}")
    print("\n均衡化后的 10×10 矩阵：")
    for row in out:
        print(" ".join(f"{v:2d}" for v in row))

    eq_hist = np.bincount(out.ravel(), minlength=LEVELS)
    print("\n均衡化后直方图：", eq_hist.tolist())

    draw_hist_png(hist, "原始直方图（10×10，16 级灰度）", outdir / "hw10_2a_hist.png")
    draw_hist_png(eq_hist, "均衡化后的直方图", outdir / "hw10_2b_eq_hist.png",
                  bar_color=(90, 170, 90))
    draw_eq_table_png(hist, prob, cdf, mapping, outdir / "hw10_2b_table.png")
    draw_matrix_png(out, "均衡化后的 10×10 像素矩阵", outdir / "hw10_3_matrix.png")
    print(f"\n4 张结果图已保存到：{outdir}")


if __name__ == "__main__":
    main()
