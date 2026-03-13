"""这个文件把扫描和读取结果拼成固定 Markdown，保证输出结构稳定。"""

from pathlib import Path
from typing import Sequence

from llm_pack.limits import TRUNCATION_NOTICE
from llm_pack.models import PackedFile


def build_markdown_document(
    root_path: Path,
    tree_lines: Sequence[str],
    packed_files: Sequence[PackedFile],
    skipped_files: Sequence[str],
    total_chars: int,
    was_truncated: bool,
) -> str:
    """固定输出结构能让 README 和截图更稳定，也方便模型理解。"""

    lines: list[str] = []
    lines.append("# 项目上下文包")
    lines.append("")
    lines.append("## 项目概览")
    lines.append("")
    lines.append(f"- 来源目录：`{root_path.as_posix()}`")
    lines.append(f"- 已打包文件数：`{len(packed_files)}`")
    lines.append(f"- 已打包字符数：`{total_chars}`")
    lines.append(f"- 跳过的文件数：`{len(skipped_files)}`")

    if was_truncated:
        lines.append(f"- 截断状态：`是`，{TRUNCATION_NOTICE}")
    else:
        lines.append("- 截断状态：`否`")

    lines.append("")
    lines.append("## 目录树")
    lines.append("")
    lines.append("```text")
    lines.extend(tree_lines)
    lines.append("```")
    lines.append("")
    lines.append("## 文件内容")
    lines.append("")

    for packed_file in packed_files:
        lines.append(f"### {packed_file.relative_path}")
        lines.append("")
        lines.append("```text")
        lines.append(packed_file.content)
        lines.append("```")

        if packed_file.was_truncated:
            lines.append("")
            lines.append(f"> {TRUNCATION_NOTICE}")

        lines.append("")

    lines.append("## 打包统计")
    lines.append("")
    lines.append(f"- 实际输出文件数：`{len(packed_files)}`")
    lines.append(f"- 实际输出字符数：`{total_chars}`")
    lines.append("")
    lines.append("## 跳过的文件")
    lines.append("")

    if skipped_files:
        for skipped_file in skipped_files:
            lines.append(f"- `{skipped_file}`")
    else:
        lines.append("- 无")

    lines.append("")

    return "\n".join(lines)
