# -*- coding: utf-8 -*-
"""
课程实践项目 6.1：转角视频测量数据处理
视频文件：Point4-4.mp4
功能：读取视频逐帧图像，灰度化与阈值T=130二值化，提取8邻域边界与连通区域，
      自动剔除图像边界角点噪声，结合圆形拟合与质心法应对运动虚影，
      通过共线一致性筛选与正交最小二乘（PCA）拟合直线，输出结果数据文本、
      1600x900角位移曲线图以及逐帧黑白结果视频(.avi)。
"""

import os
import math
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ==================== 1. 参数配置区 ====================
VIDEO_PATH = "user_uploaded_files/ttl=63d/user_uploaded/Point4-4.mp4"
OUT_DIR = "artifacts/file_generation/ttl=63d/output"
MID_DIR = "artifacts/file_generation/ttl=63d/intermediate"
PREFIX = "姓名+学号+Point4-4+"

# 图像二值化阈值（按技术要求第6.1.3节统一设定为 T = 130）
T_BIN = 130

# 连通区域形状与面积筛选参数（适配运动模糊引起的长细比增大）
AREA_MIN = 55        # 最小有效区域面积（像素），过滤底部细小噪点
AREA_MAX = 550       # 最大有效区域面积（像素），包含转轴圆心点
NPT_MIN = 15         # 边界最少像素点数要求（npt > 15）
CXB_MAX = 2.8        # 最大长细比（放宽至2.8以应对高速旋转产生的运动虚影）

# 圆形拟合误差限制与共线筛选阈值
EPS_RA_MAX = 0.15    # 平均半径比误差阈值 |1 - ra/rc|
EPS_RDR_MAX = 1.0    # 半径极差比误差阈值 (rmax - rmin)/rc
DIST_LINE_MAX = 12.0 # 共线点到拟合直线的最大垂直距离（像素）


def extract_8dir_edge(inv_binary: np.ndarray) -> np.ndarray:
    """采用8邻域腐蚀差分法提取二值图目标边缘（黑底白边）。"""
    kernel = np.ones((3, 3), np.uint8)
    eroded = cv2.erode(inv_binary, kernel, iterations=1)
    edge = cv2.subtract(inv_binary, eroded)
    return edge


def fit_circle_kasa(pts: np.ndarray):
    """
    Kasa 最小二乘圆拟合，返回圆心 (xc, yc)、拟合半径 rc、
    平均半径比误差 eps_ra、半径极差比误差 eps_rdr。
    """
    x = pts[:, 0].astype(np.float64)
    y = pts[:, 1].astype(np.float64)
    A = np.column_stack([x, y, np.ones_like(x)])
    b = -(x ** 2 + y ** 2)
    sol, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    xc = -0.5 * sol[0]
    yc = -0.5 * sol[1]
    r_sq = xc ** 2 + yc ** 2 - sol[2]
    rc = math.sqrt(max(r_sq, 1e-6))
    radii = np.sqrt((x - xc) ** 2 + (y - yc) ** 2)
    ra = float(np.mean(radii))
    eps_ra = abs(1.0 - ra / rc)
    eps_rdr = float((np.max(radii) - np.min(radii)) / rc)
    return xc, yc, rc, eps_ra, eps_rdr


def filter_collinear_points(pts: np.ndarray, dist_thresh: float = 12.0) -> np.ndarray:
    """
    通过点对连线枚举（RANSAC思想）自动剔除胶带等非共线干扰点，
    保留满足共线几何约束的最大有效点集。
    """
    n = len(pts)
    if n < 4:
        return pts
    best_inliers = None
    best_cnt = 0
    best_err = 1e9
    for i in range(n):
        for j in range(i + 1, n):
            vec = pts[j] - pts[i]
            norm = np.linalg.norm(vec)
            if norm < 10.0:
                continue
            normal = np.array([-vec[1] / norm, vec[0] / norm])
            dists = np.abs((pts - pts[i]) @ normal)
            inliers = dists < dist_thresh
            cnt = int(np.sum(inliers))
            err = float(np.sum(dists[inliers]))
            if cnt > best_cnt or (cnt == best_cnt and err < best_err):
                best_cnt = cnt
                best_err = err
                best_inliers = inliers
    if best_inliers is not None and best_cnt >= 3:
        return pts[best_inliers]
    return pts


def fit_line_pca(pts: np.ndarray, pivot_ref: np.ndarray):
    """
    基于正交最小二乘（PCA/SVD）拟合直线方向，以转轴圆心为起点确定向外方向，
    计算斜率 k = dx/dy_up、倾角 theta（左负右正，度）及线性相关系数 R。
    """
    pivot_idx = int(np.argmin(np.linalg.norm(pts - pivot_ref, axis=1)))
    pivot = pts[pivot_idx]
    mean = np.mean(pts, axis=0)
    centered = pts - mean
    _, s, vt = np.linalg.svd(centered)
    direction = vt[0]
    # 保证方向向量由转轴中心指向外侧标记点
    if np.dot(direction, mean - pivot) < 0:
        direction = -direction

    dx = float(direction[0])
    dy_up = float(-direction[1])  # 图像y向下，取反得向上分量
    angle_deg = math.degrees(math.atan2(dx, dy_up))
    slope_k = math.tan(math.radians(angle_deg))

    # 基于特征值能量比计算正交线性相关系数 R，避免垂直状态 Pearson 相关系数退化
    lam1 = float(s[0] ** 2)
    lam2 = float(s[1] ** 2) if len(s) > 1 else 0.0
    r_val = math.sqrt(lam1 / (lam1 + lam2)) if (lam1 + lam2) > 0 else 1.0
    return mean, direction, slope_k, angle_deg, r_val


def process_video():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(MID_DIR, exist_ok=True)

    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise FileNotFoundError(f"无法打开视频文件: {VIDEO_PATH}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    avi_path = os.path.join(OUT_DIR, f"{PREFIX}04结果视频.avi")
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    writer = cv2.VideoWriter(avi_path, fourcc, fps, (width, height), isColor=True)

    pivot_ref = np.array([width * 0.523, height * 0.958], dtype=np.float64)
    records = []
    circle_fit_count = 0
    centroid_fallback_count = 0

    for fidx in range(n_frames):
        ret, frame = cap.read()
        if not ret:
            break

        # 1. 灰度转换与固定阈值 T=130 二值化（>=130为白色255，<130为黑色0）
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, T_BIN, 255, cv2.THRESH_BINARY)
        inv = 255 - binary
        edge = extract_8dir_edge(inv)

        # 2. 连通区域搜索与形状/面积自动筛选
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            inv, connectivity=8
        )
        valid_pts = []
        valid_mask = np.zeros_like(inv)

        for i in range(1, num_labels):
            x, y, w, h, area = stats[i]
            # 自动剔除图像顶部边角暗影区域（非人工掩码）
            if y == 0 and (x == 0 or x + w >= width):
                continue
            cxb = max(w, h) / max(1, min(w, h))
            if not (AREA_MIN <= area <= AREA_MAX and cxb <= CXB_MAX):
                continue

            # 提取该连通区域的边缘像素点集
            comp_edge = ((labels == i) & (edge > 0))
            ys, xs = np.where(comp_edge)
            if len(xs) <= NPT_MIN:
                continue

            edge_pts = np.column_stack([xs, ys]).astype(np.float64)
            xc, yc, rc, eps_ra, eps_rdr = fit_circle_kasa(edge_pts)
            if eps_ra < EPS_RA_MAX and eps_rdr < EPS_RDR_MAX:
                valid_pts.append([xc, yc])
                circle_fit_count += 1
            else:
                # 运动模糊导致圆变扁时，采用区域重心 (xg, yg) 替代
                valid_pts.append([centroids[i][0], centroids[i][1]])
                centroid_fallback_count += 1
            valid_mask[labels == i] = 255

        pts_arr = np.array(valid_pts, dtype=np.float64)
        pts_arr = filter_collinear_points(pts_arr, DIST_LINE_MAX)

        # 3. 直线拟合与角度计算
        mean, direction, k_val, angle_deg, r_val = fit_line_pca(pts_arr, pivot_ref)
        t_sec = fidx / fps
        records.append((fidx + 1, t_sec, k_val, angle_deg, r_val))

        # 4. 生成逐帧黑白结果视频帧（白底黑点，叠加拟合直线与参数文本）
        out_frame_gray = 255 - valid_mask
        out_frame = cv2.cvtColor(out_frame_gray, cv2.COLOR_GRAY2BGR)
        p1 = (int(round(mean[0] - direction[0] * 900)), int(round(mean[1] - direction[1] * 900)))
        p2 = (int(round(mean[0] + direction[0] * 900)), int(round(mean[1] + direction[1] * 900)))
        cv2.line(out_frame, p1, p2, (0, 0, 255), 1, cv2.LINE_AA)
        for px, py in pts_arr:
            cv2.circle(out_frame, (int(round(px)), int(round(py))), 3, (0, 180, 0), 1)
        info_txt = f"Frame: {fidx+1:04d}  t={t_sec:.3f}s  Angle={angle_deg:+.2f} deg  R={r_val:.4f}"
        cv2.putText(out_frame, info_txt, (20, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        writer.write(out_frame)

        # 保存典型帧中间结果图供报告插图使用
        if fidx in (0, 15, 60, 156):
            cv2.imwrite(os.path.join(MID_DIR, f"diag_gray_{fidx:04d}.jpg"), gray)
            cv2.imwrite(os.path.join(MID_DIR, f"diag_bin_{fidx:04d}.jpg"), binary)
            cv2.imwrite(os.path.join(MID_DIR, f"diag_edge_{fidx:04d}.jpg"), 255 - edge)
            cv2.imwrite(os.path.join(MID_DIR, f"diag_res_{fidx:04d}.jpg"), out_frame)

    cap.release()
    writer.release()

    # 5. 保存结果数据文本文件
    txt_path = os.path.join(OUT_DIR, f"{PREFIX}03结果数据.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("序号, 时间(s), 斜率k,角度(度), 相关系数\n")
        for seq, t_s, k_v, ang, r_v in records:
            f.write(f"{seq:04d}, {t_s:.4f}, {k_v:.4f}, {ang:.4f}, {r_v:.4f}\n")

    # 6. 绘制 1600x900 彩色角位移曲线图
    from matplotlib import font_manager
    zh_font_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    if os.path.exists(zh_font_path):
        font_manager.fontManager.addfont(zh_font_path)
        zh_name = font_manager.FontProperties(fname=zh_font_path).get_name()
        plt.rcParams["font.sans-serif"] = [zh_name, "SimHei", "Microsoft YaHei", "DejaVu Sans"]
    else:
        plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Noto Sans CJK SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    times = [row[1] for row in records]
    angles = [row[3] for row in records]

    fig = plt.figure(figsize=(16, 9), dpi=100)
    ax = fig.add_subplot(111)
    ax.plot(times, angles, color="#2b5b84", linewidth=0.9, zorder=2)
    ax.scatter(times, angles, color="#1e3a5f", s=10, zorder=3)
    ax.set_title("角位移曲线", fontsize=20, fontweight="bold", pad=14)
    ax.set_xlabel("时间 t (s)", fontsize=15)
    ax.set_ylabel("角度 θ (°)", fontsize=15)
    ax.grid(True, color="#b0b0b0", linestyle="-", linewidth=0.7, alpha=0.7)
    ax.tick_params(labelsize=12)
    plt.tight_layout()

    jpg_path = os.path.join(OUT_DIR, f"{PREFIX}02角位移图.jpg")
    fig.savefig(jpg_path, dpi=100, format="jpg")
    plt.close(fig)

    # 输出统计摘要供自检与报告撰写使用
    angles_np = np.array(angles)
    r_np = np.array([row[4] for row in records])
    total_time = times[-1]
    total_abs_travel = float(np.sum(np.abs(np.diff(angles_np))))
    avg_rate = total_abs_travel / total_time if total_time > 0 else 0.0
    print(f"处理完成: 总帧数={len(records)}, fps={fps:.4f}, 时长={total_time:.4f}s")
    print(f"角度范围: [{angles_np.min():.4f}, {angles_np.max():.4f}] 度, 最大偏转角={np.max(np.abs(angles_np)):.4f} 度")
    print(f"总角行程={total_abs_travel:.2f} 度, 平均角速率={avg_rate:.4f} 度/s")
    print(f"相关系数R: min={r_np.min():.6f}, max={r_np.max():.6f}")
    print(f"圆拟合成功点数={circle_fit_count}, 虚影质心替代点数={centroid_fallback_count}")


if __name__ == "__main__":
    process_video()