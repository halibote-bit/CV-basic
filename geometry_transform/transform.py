import cv2
import numpy as np

img = cv2.imread('lena.jpg')
phi, psi = 30, 30
a = np.tan(np.radians(phi))
b = np.tan(np.radians(psi))

# 1. 先X剪切，再Y剪切（注：图像坐标系y向下）
M_x = np.float32([[1, a, 0], [0, 1, 0]]) # X方向剪切
M_y = np.float32([[1, 0, 0], [b, 1, 0]]) # Y方向剪切
img1 = cv2.warpAffine(img, M_x, (600, 600))
img1 = cv2.warpAffine(img1, M_y, (600, 600)) # 先X后Y

# 2. 先Y剪切，再X剪切
img2 = cv2.warpAffine(img, M_y, (600, 600))
img2 = cv2.warpAffine(img2, M_x, (600, 600)) # 先Y后X

# 3. 直接用图片右下角的矩阵 T
M_t = np.float32([[1, a, 0], [b, 1, 0]])
img3 = cv2.warpAffine(img, M_t, (600, 600))