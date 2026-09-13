import cv2
import numpy as np


# ============================================================
# 计算机视觉基础 第02次课
# NumPy数组、灰度图、彩色图、像素处理、位运算、XOR、灰度图层、水印
# ============================================================


# ============================================================
# 0. 参数设置
# ============================================================

# 修改成你自己的图片路径
IMAGE_PATH = "test.jpg"

# 数字水印图片
WATERMARK_PATH = "watermark.bmp"


# ============================================================
# 2. 创建灰度图数组
# ============================================================

print("\n" + "=" * 60)
print("2. 创建灰度图数组")
print("=" * 60)

# 创建一个 300×400 的黑色灰度图
gray_test = np.zeros((300, 400), dtype=np.uint8)

# 上半部分设置为白色
gray_test[0:150, :] = 255

# 中间区域设置为灰色
gray_test[100:200, 100:300] = 128

cv2.imshow("Gray Test", gray_test)


# ============================================================
# 3. 创建彩色图像
# ============================================================

print("\n" + "=" * 60)
print("3. 创建彩色图像")
print("=" * 60)

# 300×400×3
# 最后一个3代表 B、G、R 三个通道
color_test = np.zeros((300, 400, 3), dtype=np.uint8)

# OpenCV使用BGR
# 红色
color_test[0:100, :] = [0, 0, 255]

# 绿色
color_test[100:200, :] = [0, 255, 0]

# 蓝色
color_test[200:300, :] = [255, 0, 0]

print("彩色图shape：", color_test.shape)

cv2.imshow("Color Test", color_test)


# ============================================================
# 4. 读取真实图片
# ============================================================

print("\n" + "=" * 60)
print("4. 读取真实图片")
print("=" * 60)

img = cv2.imread(IMAGE_PATH)

if img is None:
    print("无法读取图片：", IMAGE_PATH)
    print("请检查图片路径。")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    exit()

print("图片shape：", img.shape)

h, w = img.shape[:2]

print("图片高度：", h)
print("图片宽度：", w)

if len(img.shape) == 3:
    print("图片通道数：", img.shape[2])


# ============================================================
# 5. 获取一个像素
# ============================================================

print("\n" + "=" * 60)
print("5. 获取像素")
print("=" * 60)

# y表示行，x表示列
y = 100
x = 100

if y < h and x < w:

    pixel = img[y, x]

    print("位置：", (y, x))
    print("像素值：", pixel)

    if len(img.shape) == 3:
        print("B =", pixel[0])
        print("G =", pixel[1])
        print("R =", pixel[2])


# ============================================================
# 6. 获取B、G、R三个通道
# ============================================================

print("\n" + "=" * 60)
print("6. 获取B、G、R三个通道")
print("=" * 60)

if len(img.shape) == 3:

    b = img[:, :, 0]
    g = img[:, :, 1]
    r = img[:, :, 2]

    print("B通道shape：", b.shape)
    print("G通道shape：", g.shape)
    print("R通道shape：", r.shape)

    cv2.imshow("B Channel", b)
    cv2.imshow("G Channel", g)
    cv2.imshow("R Channel", r)


# ============================================================
# 7. 彩色图转灰度图
# ============================================================

print("\n" + "=" * 60)
print("7. 彩色图转灰度图")
print("=" * 60)

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

print("彩色图shape：", img.shape)
print("灰度图shape：", gray.shape)

cv2.imshow("Original", img)
cv2.imshow("Gray", gray)


# ============================================================
# 8. 修改一个像素
# ============================================================

print("\n" + "=" * 60)
print("8. 修改一个像素")
print("=" * 60)

pixel_img = img.copy()

# 修改位置(100,100)
if h > 100 and w > 100:
    # BGR = [0, 0, 255]，即红色
    pixel_img[100, 100] = [0, 0, 255]

cv2.imshow("Modify Pixel", pixel_img)


# ============================================================
# 9. 修改一个矩形区域
# ============================================================

print("\n" + "=" * 60)
print("9. 修改矩形区域")
print("=" * 60)

rectangle_img = img.copy()

# 左上角区域变成红色
y1 = 50
y2 = min(250, h)

x1 = 50
x2 = min(250, w)

rectangle_img[y1:y2, x1:x2] = [0, 0, 255]

cv2.imshow("Modify Rectangle", rectangle_img)


# ============================================================
# 10. 图像复制
# ============================================================

print("\n" + "=" * 60)
print("10. 图像复制")
print("=" * 60)

# 真正复制一份图像
copy_img = img.copy()

# 修改copy_img不会影响原来的img
if h > 100 and w > 100:
    copy_img[100, 100] = [0, 255, 0]

cv2.imshow("Original Copy Test", img)
cv2.imshow("Copied Image", copy_img)


# ============================================================
# 11. 图像移动
# ============================================================

print("\n" + "=" * 60)
print("11. 图像移动")
print("=" * 60)

move_img = img.copy()

# 向上移动50个像素
move_pixels = 50

if h > move_pixels:

    move_img[0:h - move_pixels, :, :] = \
        img[move_pixels:h, :, :]

    # 底部空出来的区域设置为黑色
    move_img[h - move_pixels:h, :, :] = 0

cv2.imshow("Move Up", move_img)


# ============================================================
# 12. 按位AND
# ============================================================

print("\n" + "=" * 60)
print("12. 按位AND")
print("=" * 60)

a = np.uint8(170)  # 10101010
b = np.uint8(204)  # 11001100

#result_and = cv2.bitwise_and(a, b)

print("a =", a)
print("b =", b)
#print("a AND b =", result_and)


# ============================================================
# 13. 按位OR
# ============================================================

print("\n" + "=" * 60)
print("13. 按位OR")
print("=" * 60)

result_or = cv2.bitwise_or(a, b)

print("a OR b =", result_or)


# ============================================================
# 14. 按位XOR
# ============================================================

print("\n" + "=" * 60)
print("14. 按位XOR")
print("=" * 60)

result_xor = cv2.bitwise_xor(a, b)

print("a XOR b =", result_xor)


# ============================================================
# 15. XOR图像加密
# ============================================================

print("\n" + "=" * 60)
print("15. XOR图像加密")
print("=" * 60)

# 创建随机密钥
key = np.random.randint(
    0,
    256,
    size=img.shape,
    dtype=np.uint8
)

# 加密
encryption = cv2.bitwise_xor(img, key)

# 解密
decryption = cv2.bitwise_xor(encryption, key)

cv2.imshow("Key", key)
cv2.imshow("Encryption", encryption)
cv2.imshow("Decryption", decryption)


# ============================================================
# 16. 灰度图Bit Plane（位平面）提取
# ============================================================

print("\n" + "=" * 60)
print("16. 灰度图Bit Plane提取")
print("=" * 60)

# gray是0~255的8位灰度图
# 一共有8个位：
#
# 第0位：2^0 = 1
# 第1位：2^1 = 2
# 第2位：2^2 = 4
# 第3位：2^3 = 8
# 第4位：2^4 = 16
# 第5位：2^5 = 32
# 第6位：2^6 = 64
# 第7位：2^7 = 128

for i in range(8):

    # 第i位对应的权值
    mask = 2 ** i

    # 创建一个黑色图
    layer = np.zeros(
        gray.shape,
        dtype=np.uint8
    )

    # 提取第i位
    layer[(gray & mask) > 0] = 255

    cv2.imshow(
        "Bit Plane " + str(i),
        layer
    )


# ============================================================
# 17. 只提取最高位（第7位）
# ============================================================

print("\n" + "=" * 60)
print("17. 提取最高位")
print("=" * 60)

layer7 = np.zeros(
    gray.shape,
    dtype=np.uint8
)

layer7[(gray & 128) > 0] = 255

cv2.imshow("Bit Plane 7", layer7)


# ============================================================
# 18. 数字水印
# ============================================================

print("\n" + "=" * 60)
print("18. 数字水印")
print("=" * 60)

watermark = cv2.imread(
    WATERMARK_PATH,
    cv2.IMREAD_GRAYSCALE
)

if watermark is None:

    print("没有找到水印图片：", WATERMARK_PATH)
    print("跳过数字水印实验。")

else:

    # --------------------------------------------------------
    # 将水印调整成和载体图像一样大小
    # --------------------------------------------------------

    watermark = cv2.resize(
        watermark,
        (w, h)
    )

    # 将水印转换成0/1
    watermark_binary = np.zeros(
        (h, w),
        dtype=np.uint8
    )

    watermark_binary[watermark > 0] = 1

    # --------------------------------------------------------
    # 取得原图最低有效位
    # --------------------------------------------------------

    # 原图最低位：
    # img & 1
    #
    # 得到的结果只有0或者1

    lsb = cv2.bitwise_and(
        gray,
        1
    )

    # --------------------------------------------------------
    # 将水印嵌入原图最低位
    # --------------------------------------------------------

    # 先清除原图最低位
    watermarked = gray.copy()

    watermarked = watermarked & 254
    # 254 = 11111110
    #
    # 与254进行AND：
    # 最低位一定变成0
    #
    # 例如：
    # 10110101
    # 11111110
    # --------
    # 10110100

    # 再把水印写入最低位
    watermarked = watermarked | watermark_binary

    # --------------------------------------------------------
    # 从带水印图片中提取水印
    # --------------------------------------------------------

    extracted = watermarked & 1

    # 为了让人眼能够看到
    # 0 → 0
    # 1 → 255

    extracted_display = extracted * 255

    # --------------------------------------------------------
    # 显示
    # --------------------------------------------------------

    cv2.imshow(
        "Original Gray",
        gray
    )

    cv2.imshow(
        "Watermark",
        watermark_binary * 255
    )

    cv2.imshow(
        "Watermarked Image",
        watermarked
    )

    cv2.imshow(
        "Extracted Watermark",
        extracted_display
    )


# ============================================================
# 19. 等待按键
# ============================================================

print("\n" + "=" * 60)
print("所有实验完成")
print("按任意键关闭所有窗口")
print("=" * 60)

cv2.waitKey(0)
cv2.destroyAllWindows()