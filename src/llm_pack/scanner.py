"""这个文件负责目录扫描和过滤规则，尽量把“找文件”这件事单独做好。"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Sequence

from llm_pack.constants import (
    DEFAULT_IGNORED_DIRECTORIES,
    DEFAULT_IGNORED_FILENAMES,
    SUPPORTED_TEXT_FILENAMES,
    SUPPORTED_TEXT_SUFFIXES,
)
from llm_pack.models import FileEntry


def _normalize_patterns(patterns: Sequence[str] | None) -> List[str]:
    if not patterns:
        return []
    return [pattern.strip() for pattern in patterns if pattern and pattern.strip()]


def _should_ignore_directory(directory_name: str) -> bool:
    return directory_name in DEFAULT_IGNORED_DIRECTORIES


def _matches_any_pattern(relative_path: str, patterns: Sequence[str]) -> bool:
    if not patterns:
        return False

    path_object = Path(relative_path)
    basename = path_object.name

    for pattern in patterns:
        if path_object.match(pattern) or basename == pattern:
            return True

    return False


def _is_supported_text_file(path: Path) -> bool:
    if path.name in SUPPORTED_TEXT_FILENAMES:
        return True

    return path.suffix.lower() in SUPPORTED_TEXT_SUFFIXES


def iter_candidate_files(root_path: Path) -> Iterable[Path]:
    """遍历候选文件时先按目录过滤，避免后续逻辑重复判断。"""

    for current_path in sorted(root_path.rglob("*")):
        if not current_path.is_file():
            continue

        if current_path.name in DEFAULT_IGNORED_FILENAMES:
            continue

        relative_parts = current_path.relative_to(root_path).parts

        if any(_should_ignore_directory(part) for part in relative_parts[:-1]):
            continue

        yield current_path


def scan_source_files(
    root_path: Path,
    include_patterns: Sequence[str] | None = None,
    exclude_patterns: Sequence[str] | None = None,
) -> List[FileEntry]:
    """只返回应当读取的文本文件，便于后续模块保持简单。"""

    normalized_includes = _normalize_patterns(include_patterns)
    normalized_excludes = _normalize_patterns(exclude_patterns)
    entries: List[FileEntry] = []

    for candidate_path in iter_candidate_files(root_path):
        relative_path = candidate_path.relative_to(root_path).as_posix()

        if normalized_includes and not _matches_any_pattern(relative_path, normalized_includes):
            continue

        if _matches_any_pattern(relative_path, normalized_excludes):
            continue

        if not _is_supported_text_file(candidate_path):
            continue

        entries.append(
            FileEntry(
                absolute_path=candidate_path,
                relative_path=relative_path,
            )
        )

    return entries


def scan_skipped_non_text_files(
    root_path: Path,
    include_patterns: Sequence[str] | None = None,
    exclude_patterns: Sequence[str] | None = None,
) -> List[str]:
    """单独统计被跳过的非文本文件，方便最后告诉用户哪里没被打包。"""

    normalized_includes = _normalize_patterns(include_patterns)
    normalized_excludes = _normalize_patterns(exclude_patterns)
    skipped_files: List[str] = []

    for candidate_path in iter_candidate_files(root_path):
        relative_path = candidate_path.relative_to(root_path).as_posix()

        if normalized_includes and not _matches_any_pattern(relative_path, normalized_includes):
            continue

        if _matches_any_pattern(relative_path, normalized_excludes):
            continue

        if _is_supported_text_file(candidate_path):
            continue

        skipped_files.append(relative_path)

    return skipped_files


def build_tree_lines(root_path: Path, entries: Sequence[FileEntry]) -> List[str]:
    """目录树只展示会被关注的文本文件，避免把噪音再次塞回输出。"""

    included_paths = {entry.relative_path for entry in entries}
    lines: List[str] = [f"{root_path.name}/"]
    rendered_directories: set[str] = set()

    for relative_path in sorted(included_paths):
        parts = relative_path.split("/")

        for index, part in enumerate(parts[:-1], start=1):
            directory_path = "/".join(parts[:index])

            if directory_path in rendered_directories:
                continue

            rendered_directories.add(directory_path)
            indent = "  " * (index - 1)
            lines.append(f"{indent}{part}/")

        indent = "  " * (len(parts) - 1)
        lines.append(f"{indent}{parts[-1]}")

    return lines
