"""这个文件专门处理长度限制，避免截断逻辑散落在格式化流程里。"""

from __future__ import annotations

from typing import List, Sequence

from llm_pack.models import PackedFile


TRUNCATION_NOTICE = "内容因长度限制被截断，已达到字符上限。"


def apply_character_limit(
    packed_files: Sequence[PackedFile],
    max_chars: int | None,
) -> tuple[List[PackedFile], bool, int]:
    """按文件顺序截断，规则简单直接，方便用户预测结果。"""

    if max_chars is None:
        total_chars = sum(item.included_char_count for item in packed_files)
        return list(packed_files), False, total_chars

    remaining_chars = max_chars
    limited_files: List[PackedFile] = []
    was_truncated = False
    total_chars = 0

    for packed_file in packed_files:
        if remaining_chars <= 0:
            was_truncated = True
            break

        if packed_file.original_char_count <= remaining_chars:
            limited_files.append(packed_file)
            remaining_chars -= packed_file.original_char_count
            total_chars += packed_file.original_char_count
            continue

        truncated_content = packed_file.content[:remaining_chars]
        limited_files.append(
            PackedFile(
                relative_path=packed_file.relative_path,
                content=truncated_content,
                original_char_count=packed_file.original_char_count,
                included_char_count=len(truncated_content),
                was_truncated=True,
            )
        )
        total_chars += len(truncated_content)
        was_truncated = True
        remaining_chars = 0
        break

    if len(limited_files) < len(packed_files):
        was_truncated = True

    return limited_files, was_truncated, total_chars
