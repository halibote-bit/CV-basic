"""作业 9.2：自主编写程序（限 20 行），获得任意一张图的所有边界（Canny 边缘检测）。"""

import cv2
from pathlib import Path


def get_edges(image_path, output_path="edges.png"):
    img = cv2.imread(str(image_path))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)
    cv2.imwrite(str(output_path), edges)
    return edges


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    e = get_edges(here.parent / "geometry_transform/AffineTransformation/lena.jpg",
                  here / "hw9_2_edges.png")
    cv2.imshow("edges", e)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
