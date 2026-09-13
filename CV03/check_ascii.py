"""检查 txt 文件是否为纯 ASCII 文本。

3.4 的 watermark_color_text.py 会把文章按 ASCII 编码写入图片，
所以文章必须是纯英文（ASCII）内容。本脚本用于运行前快速检查。

用法：
    python check_ascii.py                 # 检查本目录下所有 .txt 文件
    python check_ascii.py article.txt     # 检查指定文件（可传多个）
"""
from pathlib import Path
import sys


CV03_DIR = Path(__file__).resolve().parent
PRINT_LIMIT = 20


def resolve(path_text):
    """先按用户输入的路径找，找不到就到脚本所在目录里找。"""
    path = Path(path_text)
    if path.exists():
        return path
    candidate = CV03_DIR / path_text
    return candidate if candidate.exists() else path


def find_issues(data):
    """找出非 ASCII 字节和控制字符，返回 (行号, 列号, 字节值) 列表。"""
    non_ascii = []
    controls = []
    line, column = 1, 1
    for byte in data:
        if byte == 0x0A:  # 换行
            line += 1
            column = 1
            continue
        if byte == 0x0D:  # 回车
            continue
        if byte > 0x7F:
            non_ascii.append((line, column, byte))
        elif byte < 0x20 and byte != 0x09:  # 制表符以外不可见字符
            controls.append((line, column, byte))
        column += 1
    return non_ascii, controls


def check_file(path):
    print("=" * 64)
    print("检查文件：", path)
    if not path.is_file():
        print("结果：文件不存在，跳过。")
        return None

    data = path.read_bytes()
    non_ascii, controls = find_issues(data)
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        text = None

    print("文件大小：", len(data), "字节")
    if data.startswith(b"\xef\xbb\xbf"):
        print("提示：文件开头有 UTF-8 BOM（EF BB BF），建议去掉后再用。")

    if text is not None:
        print("字符数：", len(text))
        if controls:
            print("控制字符数量：", len(controls), "（制表/换行/回车以外的不可见字符）")
        print("结果：是纯 ASCII 文本，可以直接用于 3.4。")
        return True

    ratio = len(non_ascii) / len(data) * 100 if data else 0.0
    print("非 ASCII 字节数：", len(non_ascii), "（占 %.2f%%）" % ratio)
    print("前若干处非 ASCII 字节（行号、列号从 1 开始）：")
    for line, column, byte in non_ascii[:PRINT_LIMIT]:
        print("  行 %d，列 %d，字节 0x%02X" % (line, column, byte))
    if len(non_ascii) > PRINT_LIMIT:
        print("  ...（其余 %d 处已省略）" % (len(non_ascii) - PRINT_LIMIT))

    try:
        data.decode("utf-8")
        print("编码推测：内容符合 UTF-8，多半是中文等非 ASCII 文本。")
    except UnicodeDecodeError:
        print("编码推测：不是合法 UTF-8，可能是 GBK 等其他编码。")

    print("结果：不是纯 ASCII 文本，不能直接用于 3.4，需要换成纯英文内容。")
    return False


def main(argv):
    targets = argv[1:]
    if not targets:
        targets = sorted(p.name for p in CV03_DIR.glob("*.txt"))
        if not targets:
            print("本目录下没有找到 .txt 文件：", CV03_DIR)
            print("用法：python check_ascii.py article.txt")
            return
        print("未指定文件，检查本目录下全部 .txt 文件。")

    results = [check_file(resolve(name)) for name in targets]
    checked = [ok for ok in results if ok is not None]
    print("=" * 64)
    print("小结：共检查 %d 个文件，其中纯 ASCII 的有 %d 个。" % (len(checked), sum(checked)))


if __name__ == "__main__":
    main(sys.argv)
