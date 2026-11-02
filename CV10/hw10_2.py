"""作业 10.2 第 5 问：任选一张彩色图，读取灰度图数据并进行直方图均衡化。

基于 hw10_1.py 的均衡化方法修改而来，处理对象为 256 级灰度的真实照片。
要求输出：
  1) 处理前后的直方图；
  2) 处理前后实际图的累计频率分布图（CDF 曲线）；
  3) 处理前后的图像。

输出文件（与脚本同目录）：
  hw10_5_before_after.png  处理前后图像对比
  hw10_5_hist.png          处理前后直方图
  hw10_5_cdf.png           处理前后累计频率分布（CDF）曲线
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEFAULT_IMAGE = (Path(__file__).resolve().parent.parent
                 / "CV02" / "images" / "watermark" / "微信图片_20260921161322_329_17.jpg")
LEVELS = 256

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]


def zh_font(size: int) -> ImageFont.FreeTypeFont:
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def imread_unicode(path: Path) -> np.ndarray:
    """cv2.imread 不支持中文路径，改用 fromfile + imdecode。"""
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise OSError(f"无法读取图像：{path}")
    return img


def equalize_hist(img: np.ndarray):
    """直方图均衡化（手写实现，与 hw10_1 相同的方法）。

    new_k = round((L-1)·s_k)，用纯整数运算避免浮点误差。
    返回 (均衡化后的图像, 均衡化前的直方图)。
    """
    total = img.size
    hist = np.bincount(img.ravel(), minlength=LEVELS)
    mapping = np.array([((LEVELS - 1) * c + total // 2) // total
                        for c in np.cumsum(hist)], dtype=np.int64)
    return mapping[img].astype(np.uint8), hist


def to_png_bytes(canvas_bgr: np.ndarray) -> bytes:
    ok, buf = cv2.imencode(".png", canvas_bgr)
    assert ok
    return buf.tobytes()


def draw_hist(counts: np.ndarray, title: str) -> np.ndarray:
    """画 256 级灰度直方图（细柱）。"""
    W, H = 720, 380
    left, right, top, bottom = 60, 20, 46, 44
    pw, ph = W - left - right, H - top - bottom
    canvas = np.full((H, W, 3), 255, np.uint8)
    vmax = max(int(counts.max()), 1)

    cv2.line(canvas, (left, top), (left, top + ph), (0, 0, 0), 2)
    cv2.line(canvas, (left, top + ph), (left + pw, top + ph), (0, 0, 0), 2)
    bw = pw / LEVELS
    for k in range(LEVELS):
        x0 = int(left + k * bw)
        y0 = top + ph - int(round(counts[k] / vmax * ph))
        cv2.rectangle(canvas, (x0, y0), (x0 + max(int(bw) - 1, 1), top + ph),
                      (70, 120, 200), -1)
    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        y = top + ph - int(round(frac * ph))
        cv2.line(canvas, (left - 4, y), (left, y), (0, 0, 0), 1)
        v = int(round(frac * vmax))
        cv2.putText(canvas, str(v), (left - 38, y + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
    for k in (0, 64, 128, 192, 255):
        x = int(left + k / 255 * pw)
        cv2.putText(canvas, str(k), (x - 10, top + ph + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)

    im = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    d.text((W // 2 - len(title) * 11, 10), title, font=zh_font(20), fill=(0, 0, 0))
    d.text((W // 2 - 50, H - 30), "灰度级", font=zh_font(15), fill=(0, 0, 0))
    # 竖排 y 轴标签，避免与刻度数字重叠
    f_l = zh_font(15)
    label = "频数"
    y0 = top + ph // 2 - len(label) * 19 // 2
    for i, ch in enumerate(label):
        d.text((8, y0 + i * 19), ch, font=f_l, fill=(0, 0, 0))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def draw_cdf(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    """处理前后累计频率分布（CDF）曲线。"""
    W, H = 720, 420
    left, right, top, bottom = 64, 20, 46, 46
    pw, ph = W - left - right, H - top - bottom
    canvas = np.full((H, W, 3), 255, np.uint8)
    n = before.size
    cdf_b = np.cumsum(np.bincount(before.ravel(), minlength=LEVELS)) / n
    cdf_a = np.cumsum(np.bincount(after.ravel(), minlength=LEVELS)) / n

    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        y = top + ph - int(round(frac * ph))
        cv2.line(canvas, (left - 4, y), (left, y), (0, 0, 0), 1)
        cv2.putText(canvas, f"{frac:.2f}", (left - 46, y + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
    for k in (0, 64, 128, 192, 255):
        x = int(left + k / 255 * pw)
        cv2.putText(canvas, str(k), (x - 10, top + ph + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.line(canvas, (left, top), (left, top + ph), (0, 0, 0), 2)
    cv2.line(canvas, (left, top + ph), (left + pw, top + ph), (0, 0, 0), 2)

    def draw_curve(cdf, color):
        pts = [(int(left + k / 255 * pw),
                top + ph - int(round(float(cdf[k]) * ph))) for k in range(LEVELS)]
        for p0, p1 in zip(pts[:-1], pts[1:]):
            cv2.line(canvas, p0, p1, color, 2, cv2.LINE_AA)

    draw_curve(cdf_b, (60, 60, 220))     # 红(=BGR 220,60,60 之前弄反过，这里直接 BGR)
    draw_curve(cdf_a, (60, 170, 60))

    im = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    d.text((W // 2 - 170, 10), "处理前后累计频率分布图（CDF）",
           font=zh_font(20), fill=(0, 0, 0))
    d.text((W // 2 - 60, H - 32), "灰度级", font=zh_font(15), fill=(0, 0, 0))
    # 竖排 y 轴标签，避免与刻度数字重叠
    f_l = zh_font(15)
    label = "累计频率"
    y0 = top + ph // 2 - len(label) * 19 // 2
    for i, ch in enumerate(label):
        d.text((6, y0 + i * 19), ch, font=f_l, fill=(0, 0, 0))
    # 图例
    d.rectangle((W - 210, 62, W - 190, 78), fill=(220, 60, 60))
    d.text((W - 184, 62), "均衡化前", font=zh_font(15), fill=(0, 0, 0))
    d.rectangle((W - 210, 88, W - 190, 104), fill=(60, 170, 60))
    d.text((W - 184, 88), "均衡化后", font=zh_font(15), fill=(0, 0, 0))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def main() -> None:
    parser = argparse.ArgumentParser(description="作业 10.2 第 5 问：彩色图直方图均衡化。")
    parser.add_argument("--input", type=Path, default=DEFAULT_IMAGE)
    parser.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--show-width", type=int, default=330,
                        help="对比图中单张图像的显示宽度。")
    args = parser.parse_args()
    outdir = args.outdir

    color = imread_unicode(args.input)
    gray = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY)
    after, hist_before = equalize_hist(gray)
    hist_after = np.bincount(after.ravel(), minlength=LEVELS)

    # 1) 处理前后图像对比
    def resize_to(im, width):
        scale = width / im.shape[1]
        return cv2.resize(im, (width, int(round(im.shape[0] * scale))),
                          interpolation=cv2.INTER_AREA)

    b = resize_to(gray, args.show_width)
    a = resize_to(after, args.show_width)
    h = max(b.shape[0], a.shape[0])
    gap = np.full((h + 42, 16, 3), 255, np.uint8)
    def tile(im, label):
        t = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        head = np.full((42, im.shape[1], 3), 255, np.uint8)
        t = np.vstack([head, t])
        im_pil = Image.fromarray(cv2.cvtColor(t, cv2.COLOR_BGR2RGB))
        ImageDraw.Draw(im_pil).text((im.shape[1] // 2 - 52, 10), label,
                                    font=zh_font(20), fill=(0, 0, 0))
        return cv2.cvtColor(np.array(im_pil), cv2.COLOR_RGB2BGR)
    tb, ta = tile(b, "均衡化前"), tile(a, "均衡化后")
    def pad(im):
        p = np.full((h + 42, im.shape[1], 3), 255, np.uint8)
        p[:im.shape[0], :im.shape[1]] = im
        return p
    compare = np.hstack([pad(tb), gap, pad(ta)])
    cv2.imwrite(str(outdir / "hw10_5_before_after.png"), compare)

    # 2) 处理前后直方图
    h1 = draw_hist(hist_before, "均衡化前的直方图")
    h2 = draw_hist(hist_after, "均衡化后的直方图")
    cv2.imwrite(str(outdir / "hw10_5_hist.png"), np.vstack([h1, h2]))

    # 3) 处理前后累计频率分布图
    cv2.imwrite(str(outdir / "hw10_5_cdf.png"), draw_cdf(gray, after))

    print(f"输入图像：{args.input}")
    print(f"灰度图尺寸：{gray.shape[1]}×{gray.shape[0]}，共 {gray.size} 像素")
    print(f"3 张结果图已保存到：{outdir}")


if __name__ == "__main__":
    main()
