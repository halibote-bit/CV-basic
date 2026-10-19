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
        "--no-window",
        action="store_true",
        help="Save the image without opening a display window.",
    )
    args = parser.parse_args()

    points, faces = load_mesh(args.data)
    pixel_by_id, transform = perspective_project(points)
    render_wireframe(pixel_by_id, faces, args.output)

    print(f"Read {len(points)} points and {len(faces)} quadrilateral faces from: {args.data}")
    print("Perspective coordinate transform T (camera axes as rows):")
    print(np.array2string(transform, precision=6, suppress_small=True))
    print("Projection: xs = d * xc / zc, ys = d * yc / zc, with d = 1.0")
    print(f"Image coordinates: xd = 400 + 500 * xs, yd = 300 - 500 * ys")
    print(f"Saved {IMAGE_WIDTH}x{IMAGE_HEIGHT} image to: {args.output}")

    if not args.no_window:
        image = cv2.imread(str(args.output))
        if image is None:
            raise OSError(f"OpenCV could not reopen the saved image: {args.output}")
        cv2.imshow("3DS Perspective Wireframe", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
