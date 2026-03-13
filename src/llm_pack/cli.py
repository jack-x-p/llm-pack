"""这个文件提供命令行入口，目标是让第一次使用也能看懂发生了什么。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from llm_pack.constants import DEFAULT_OUTPUT_FILENAME
from llm_pack.packer import pack_directory
from llm_pack.scanner import build_tree_lines, scan_source_files


def create_argument_parser() -> argparse.ArgumentParser:
    """参数设计保持朴素，降低新用户理解门槛。"""

    parser = argparse.ArgumentParser(
        prog="llm-pack",
        description="把杂乱项目和笔记打包成适合 AI 使用的整洁上下文。",
    )
    subparsers = parser.add_subparsers(dest="command")

    pack_parser = subparsers.add_parser("pack", help="打包目录并生成 Markdown 文件")
    pack_parser.add_argument("source", help="要打包的目录路径")
    pack_parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_FILENAME,
        help="输出 Markdown 文件路径，默认是当前目录下的 PACKED_CONTEXT.md",
    )
    pack_parser.add_argument(
        "--max-chars",
        type=int,
        default=None,
        help="限制打包后的总字符数，避免上下文过长",
    )
    pack_parser.add_argument(
        "--include",
        action="append",
        default=[],
        help="只包含匹配规则的文件，可重复传入",
    )
    pack_parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="排除匹配规则的文件，可重复传入",
    )

    tree_parser = subparsers.add_parser("tree", help="只显示可打包文件的目录树")
    tree_parser.add_argument("source", help="要扫描的目录路径")
    tree_parser.add_argument(
        "--include",
        action="append",
        default=[],
        help="只包含匹配规则的文件，可重复传入",
    )
    tree_parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="排除匹配规则的文件，可重复传入",
    )

    subparsers.add_parser("version", help="显示当前版本")

    return parser


def _validate_source_path(source: str) -> Path:
    source_path = Path(source).resolve()

    if not source_path.exists():
        raise ValueError(f"路径不存在：{source_path.as_posix()}")

    if not source_path.is_dir():
        raise ValueError(f"路径不是目录：{source_path.as_posix()}")

    return source_path


def _run_pack_command(arguments: argparse.Namespace) -> int:
    source_path = _validate_source_path(arguments.source)
    output_path = Path(arguments.output).resolve()
    result = pack_directory(
        source_path=source_path,
        output_path=output_path,
        include_patterns=arguments.include,
        exclude_patterns=arguments.exclude,
        max_chars=arguments.max_chars,
    )

    print(f"打包完成：{result.output_path.as_posix()}")
    print(f"已输出文件数：{result.included_file_count}")
    print(f"已输出字符数：{result.included_char_count}")
    print(f"跳过的文件数：{result.skipped_binary_count}")

    if result.was_truncated:
        print("提示：内容因长度限制被截断，已达到字符上限。")

    return 0


def _run_tree_command(arguments: argparse.Namespace) -> int:
    source_path = _validate_source_path(arguments.source)
    source_files = scan_source_files(
        source_path,
        include_patterns=arguments.include,
        exclude_patterns=arguments.exclude,
    )

    if not source_files:
        raise ValueError("没有找到可展示的文本文件，请检查目录或过滤规则。")

    for line in build_tree_lines(source_path, source_files):
        print(line)

    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = create_argument_parser()
    arguments = parser.parse_args(argv)

    if arguments.command is None:
        parser.print_help()
        return 0

    try:
        if arguments.command == "pack":
            return _run_pack_command(arguments)

        if arguments.command == "tree":
            return _run_tree_command(arguments)

        if arguments.command == "version":
            print("llm-pack 0.1.0")
            return 0

        parser.print_help()
        return 1
    except ValueError as error:
        print(f"错误：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
