"""Render the 3DS mesh as the perspective wireframe requested in exercise 8.1."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np


IMAGE_WIDTH = 800
IMAGE_HEIGHT = 600
SCALE = 500.0
PROJECTION_DISTANCE = 1.0
VIEWPOINT = np.array([500.0, 500.0, 500.0])
LOOK_AT = np.array([10.0, 10.0, 10.0])
WORLD_UP = np.array([0.0, 0.0, 1.0])
EXPECTED_POINT_COUNT = 200
EXPECTED_FACE_COUNT = 240


def load_mesh(path: Path) -> Tuple[Dict[int, np.ndarray], List[Tuple[int, int, int, int]]]:
    """Read point and quad records from the course's 3DS text format."""
    points: Dict[int, np.ndarray] = {}
    faces: List[Tuple[int, int, int, int]] = []
    section = ""

    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as exc:
        raise OSError(f"Cannot read mesh file: {path}") from exc

    for line_number, line in enumerate(lines, start=1):
        record = line.strip()
        upper_record = record.upper()
        if upper_record == "POINT DATA":
            section = "points"
            continue
        if upper_record in {"FACE DATA", "FACES DATA"}:
            section = "faces"
            continue
        if upper_record.startswith("END DATA"):
            break
        if not section or "," not in record:
            continue

        fields = [field.strip() for field in record.split(",")]
        expected_fields = 4 if section == "points" else 5
        if len(fields) != expected_fields:
            continue

        try:
            record_id = int(fields[0])
            if section == "points":
                point = np.array([float(value) for value in fields[1:]], dtype=np.float64)
                if record_id in points:
                    raise ValueError(f"duplicate point id {record_id}")
                points[record_id] = point
            else:
                vertex_ids = tuple(int(value) for value in fields[1:])
                faces.append(vertex_ids)
        except ValueError as exc:
            raise ValueError(f"Invalid {section} record on line {line_number}: {line}") from exc

    if len(points) != EXPECTED_POINT_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_POINT_COUNT} points in {path}, found {len(points)}."
        )
    if len(faces) != EXPECTED_FACE_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_FACE_COUNT} quadrilateral faces in {path}, found {len(faces)}."
        )

    missing_ids = sorted({vertex_id for face in faces for vertex_id in face} - points.keys())
    if missing_ids:
        raise ValueError(f"Faces reference missing point ids: {missing_ids[:10]}")

    return points, faces


def perspective_project(
    points: Dict[int, np.ndarray],
) -> Tuple[Dict[int, Tuple[float, float]], np.ndarray]:
    """Transform world points into camera coordinates, then project to the image plane."""
    forward = LOOK_AT - VIEWPOINT
    forward /= np.linalg.norm(forward)

    right = np.cross(WORLD_UP, forward)
    right_length = np.linalg.norm(right)
    if right_length == 0:
        raise ValueError("The world-up vector cannot be parallel to the viewing direction.")
    right /= right_length

    camera_up = np.cross(forward, right)
    camera_up /= np.linalg.norm(camera_up)

    # Rows of T are the camera axes expressed in world coordinates.
    transform = np.vstack((right, camera_up, forward))
    point_ids = sorted(points)
    world_points = np.array([points[point_id] for point_id in point_ids])
    camera_points = (world_points - VIEWPOINT) @ transform.T
    depths = camera_points[:, 2]
    if np.any(depths <= 0):
        behind = [point_ids[i] for i, depth in enumerate(depths) if depth <= 0]
        raise ValueError(f"Points are on or behind the view plane: {behind[:10]}")

    projected = PROJECTION_DISTANCE * camera_points[:, :2] / depths[:, np.newaxis]
    pixels = np.column_stack(
        (
            IMAGE_WIDTH / 2 + SCALE * projected[:, 0],
            IMAGE_HEIGHT / 2 - SCALE * projected[:, 1],
        )
    )
    pixel_by_id = {
        point_id: (float(pixel[0]), float(pixel[1]))
        for point_id, pixel in zip(point_ids, pixels)
    }
    return pixel_by_id, transform


def render_wireframe(
    pixel_by_id: Dict[int, Tuple[float, float]],
    faces: List[Tuple[int, int, int, int]],
    output_path: Path,
) -> None:
    """Draw each unique mesh edge once and save the 800x600 result."""
    image = np.full((IMAGE_HEIGHT, IMAGE_WIDTH, 3), 255, dtype=np.uint8)
    edges = {
        tuple(sorted((face[index], face[(index + 1) % 4])))
        for face in faces
        for index in range(4)
        if face[index] != face[(index + 1) % 4]
    }

    for start_id, end_id in sorted(edges):
        start = tuple(int(round(value)) for value in pixel_by_id[start_id])
        end = tuple(int(round(value)) for value in pixel_by_id[end_id])
        cv2.line(image, start, end, (45, 95, 170), 1, cv2.LINE_AA)

    for x, y in pixel_by_id.values():
        cv2.circle(image, (int(round(x)), int(round(y))), 2, (35, 65, 120), -1, cv2.LINE_AA)

    cv2.putText(
        image,
        "Perspective wireframe | V=(500,500,500), D=(10,10,10)",
        (18, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.52,
        (45, 55, 75),
        1,
        cv2.LINE_AA,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(output_path), image):
        raise OSError(f"OpenCV failed to save the rendered image: {output_path}")


def write_calculation_report(
    points: Dict[int, np.ndarray],
    faces: List[Tuple[int, int, int, int]],
    pixel_by_id: Dict[int, Tuple[float, float]],
    transform: np.ndarray,
    report_path: Path,
) -> None:
    """Save the formulas and a worked point example alongside the rendered image."""
    forward = transform[2]
    view_distance = float(np.linalg.norm(LOOK_AT - VIEWPOINT))
    example_id = min(points)
    example_world = points[example_id]
    example_camera = transform @ (example_world - VIEWPOINT)
    example_projected = (
        PROJECTION_DISTANCE * example_camera[:2] / example_camera[2]
    )
    example_pixel = pixel_by_id[example_id]
    unique_edge_count = len(
        {
            tuple(sorted((face[index], face[(index + 1) % 4])))
            for face in faces
            for index in range(4)
            if face[index] != face[(index + 1) % 4]
        }
    )

    report = f"""作业 8.1：3DS 四边形网格透视投影——关键步骤

步骤 1：读取并检查数据
从 3DS.txt 读取到 {len(points)} 个三维点和 {len(faces)} 个四边形面。
每个面由 4 个点的序号组成；所有点序号均已检查有效。

步骤 2：建立视点坐标系并计算变换矩阵 T
视点 V = {np.array2string(VIEWPOINT, precision=4)}
目标点 D = {np.array2string(LOOK_AT, precision=4)}
视线方向单位向量 c = (D - V) / |D - V|
|D - V| = {view_distance:.6f}
c = {np.array2string(forward, precision=6, suppress_small=True)}
以自然坐标系 Z 轴 (0, 0, 1) 为向上参考方向，计算右向量
a = normalize((0, 0, 1) × c)，再计算 b = c × a。
T 的每一行依次为 a、b、c（方向余弦矩阵）：
{np.array2string(transform, precision=6, suppress_small=True)}

步骤 3：平移并变换到视点坐标系
对每个自然坐标系点 P，先以视点为原点，再左乘 T：
[xc, yc, zc]^T = T · (P - V)
其中 zc 是点沿视线方向的深度；本程序检查并拒绝 zc <= 0 的点。

步骤 4：计算投影平面坐标
d = {PROJECTION_DISTANCE:.1f}
xs = d · xc / zc，ys = d · yc / zc

步骤 5：换算为图像设备坐标
图像宽 × 高 = {IMAGE_WIDTH} × {IMAGE_HEIGHT}，比例 scale = {SCALE:.0f}。
以图像中心 ({IMAGE_WIDTH // 2}, {IMAGE_HEIGHT // 2}) 为原点；图像 y 轴向下：
xd = {IMAGE_WIDTH // 2} + scale · xs
yd = {IMAGE_HEIGHT // 2} - scale · ys

步骤 6：绘制并保存四边形网格
沿每个四边形的 4 条边绘制线段，共去重为 {unique_edge_count} 条唯一边；
同时标记 200 个投影点，生成 {IMAGE_WIDTH} × {IMAGE_HEIGHT} 结果图。

点 {example_id:04d} 的完整计算示例
自然坐标 P = {np.array2string(example_world, precision=4)}
视点坐标 (xc, yc, zc) = {np.array2string(example_camera, precision=6)}
投影平面坐标 (xs, ys) = {np.array2string(example_projected, precision=8)}
图像像素坐标 (xd, yd) = ({example_pixel[0]:.3f}, {example_pixel[1]:.3f})
"""

    report_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        report_path.write_text(report, encoding="utf-8")
    except OSError as exc:
        raise OSError(f"Cannot write calculation report: {report_path}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the 3DS perspective wireframe.")
    parser.add_argument(
        "data",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent / "3DS.txt",
        help="Path to 3DS.txt (default: next to this script).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "3DS_perspective.png",
        help="Output image path (default: 3DS_perspective.png next to this script).",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path(__file__).resolve().parent / "3DS_perspective_steps.txt",
        help="Calculation report path (default: 3DS_perspective_steps.txt next to this script).",
    )
    parser.add_argument(
        "--no-window",
        action="store_true",
        help="Save the image without opening a display window.",
    )
    args = parser.parse_args()

    points, faces = load_mesh(args.data)
    pixel_by_id, transform = perspective_project(points)
    render_wireframe(pixel_by_id, faces, args.output)
    write_calculation_report(points, faces, pixel_by_id, transform, args.report)

    print(f"步骤 1：从 {args.data} 读取 {len(points)} 个点、{len(faces)} 个四边形面。")
    print("步骤 2：视点坐标系变换矩阵 T（各行依次为 a、b、c）：")
    print(np.array2string(transform, precision=6, suppress_small=True))
    print("步骤 3：将点平移到视点 V，再乘 T 得到视点坐标 (xc, yc, zc)。")
    print(f"步骤 4：透视投影 xs=d*xc/zc, ys=d*yc/zc，d={PROJECTION_DISTANCE:.1f}。")
    print(f"步骤 5：设备坐标 xd=400+500*xs，yd=300-500*ys。")
    print(f"步骤 6：绘制四边形边线并保存 {IMAGE_WIDTH}x{IMAGE_HEIGHT} 图像：{args.output}")
    print(f"关键步骤和点 {min(points):04d} 的计算示例已写入：{args.report}")

    if not args.no_window:
        image = cv2.imread(str(args.output))
        if image is None:
            raise OSError(f"OpenCV could not reopen the saved image: {args.output}")
        cv2.imshow("3DS Perspective Wireframe", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
