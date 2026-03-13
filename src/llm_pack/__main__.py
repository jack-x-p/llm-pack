"""这个文件让用户可以直接通过 python -m llm_pack 运行工具。"""

from llm_pack.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
