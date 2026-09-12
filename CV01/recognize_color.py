from pathlib import Path

from PIL import Image

# 以脚本所在目录为基准，这样在任意目录下运行都能找到图片
base_dir = Path(__file__).resolve().parent

for n in range(1, 11):
    image = Image.open(base_dir / f"image{n}.png").convert("RGB")

    width, height = image.size
    x = width // 4
    y = height // 2
    r, g, b = image.getpixel((x, y))

    print(f"image{n}.png", "坐标:", (x, y), "RGB:", (r, g, b), f"HEX: #{r:02X}{g:02X}{b:02X}")
