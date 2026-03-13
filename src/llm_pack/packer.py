"""这个文件负责串起扫描、读取和格式化流程，让 CLI 保持尽量薄。"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from llm_pack.formatter import build_markdown_document
from llm_pack.limits import apply_character_limit
from llm_pack.models import PackResult, PackedFile
from llm_pack.reader import read_text_file
from llm_pack.scanner import build_tree_lines, scan_skipped_non_text_files, scan_source_files


def _load_packed_files(source_files: Sequence) -> list[PackedFile]:
    packed_files: list[PackedFile] = []

    for source_file in source_files:
        content = read_text_file(source_file.absolute_path)
        packed_files.append(
            PackedFile(
                relative_path=source_file.relative_path,
                content=content,
                original_char_count=len(content),
                included_char_count=len(content),
                was_truncated=False,
            )
        )

    return packed_files


def pack_directory(
    source_path: Path,
    output_path: Path,
    include_patterns: Sequence[str] | None = None,
    exclude_patterns: Sequence[str] | None = None,
    max_chars: int | None = None,
) -> PackResult:
    """打包流程保持单入口，便于 CLI 和测试共用同一套行为。"""

    source_files = scan_source_files(
        source_path,
        include_patterns=include_patterns,
        exclude_patterns=exclude_patterns,
    )

    if not source_files:
        raise ValueError("没有找到可打包的文本文件，请检查目录或过滤规则。")

    skipped_files = scan_skipped_non_text_files(
        source_path,
        include_patterns=include_patterns,
        exclude_patterns=exclude_patterns,
    )

    packed_files = _load_packed_files(source_files)
    limited_files, was_truncated, total_chars = apply_character_limit(
        packed_files,
        max_chars=max_chars,
    )
    tree_lines = build_tree_lines(source_path, source_files)
    markdown_document = build_markdown_document(
        root_path=source_path,
        tree_lines=tree_lines,
        packed_files=limited_files,
        skipped_files=skipped_files,
        total_chars=total_chars,
        was_truncated=was_truncated,
    )

    # 允许直接输出到新目录，减少用户第一次使用时的路径摩擦。
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown_document, encoding="utf-8")

    return PackResult(
        output_path=output_path,
        included_file_count=len(limited_files),
        included_char_count=total_chars,
        skipped_binary_count=len(skipped_files),
        skipped_files=list(skipped_files),
        was_truncated=was_truncated,
    )
