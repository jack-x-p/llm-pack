"""这个文件负责读取文本内容，核心目标是给 Windows 用户一个尽量稳的默认体验。"""

from pathlib import Path


ENCODINGS_TO_TRY = [
    "utf-8",
    "utf-8-sig",
    "gbk",
    "gb18030",
]


def read_text_file(file_path: Path) -> str:
    """优先尝试常见编码，避免中文项目一上来就因为编码失败。"""

    raw_bytes = file_path.read_bytes()

    for encoding_name in ENCODINGS_TO_TRY:
        try:
            return raw_bytes.decode(encoding_name)
        except UnicodeDecodeError:
            continue

    raise ValueError(f"文件编码无法识别：{file_path.as_posix()}")
