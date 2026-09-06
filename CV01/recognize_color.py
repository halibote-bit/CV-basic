from PIL import Image

for n in range(1, 11):
    image = Image.open(f"image{n}.png").convert("RGB")

    width, height = image.size
    x = width // 4
    y = height // 2
    r, g, b = image.getpixel((x, y))

    print(f"image{n}.png", "坐标:", (x, y), "RGB:", (r, g, b), f"HEX: #{r:02X}{g:02X}{b:02X}")
