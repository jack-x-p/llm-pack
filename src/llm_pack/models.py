"""这个文件定义简单数据结构，让各模块只交流必要信息。"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import List


@dataclass(frozen=True)
class FileEntry:
    """单个文本文件的最小描述。"""

    absolute_path: Path
    relative_path: str


@dataclass(frozen=True)
class PackedFile:
    """已经读取完成、可用于输出的文件内容。"""

    relative_path: str
    content: str
    original_char_count: int
    included_char_count: int
    was_truncated: bool = False


@dataclass
class PackResult:
    """打包结果既要给 CLI 用，也要给测试直接断言。"""

    output_path: Path
    included_file_count: int
    included_char_count: int
    skipped_binary_count: int
    skipped_files: List[str] = field(default_factory=list)
    was_truncated: bool = False
