"""这个文件用于测试目录扫描和过滤规则，确保打包结果稳定可预测。"""

from pathlib import Path
import tempfile
import unittest

from llm_pack.scanner import scan_source_files


class ScannerTests(unittest.TestCase):
    """这些测试覆盖最容易出错的过滤逻辑。"""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def write_text(self, relative_path: str, content: str) -> None:
        file_path = self.root / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")

    def write_bytes(self, relative_path: str, content: bytes) -> None:
        file_path = self.root / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(content)

    def test_scan_source_files_ignores_default_directories(self) -> None:
        self.write_text("src/main.py", "print('ok')")
        self.write_text("node_modules/lib.js", "console.log('skip')")
        self.write_text(".git/config", "[core]")
        self.write_text("dist/output.js", "compiled")

        entries = scan_source_files(self.root)

        relative_paths = [entry.relative_path for entry in entries]

        self.assertEqual(relative_paths, ["src/main.py"])

    def test_scan_source_files_respects_include_patterns(self) -> None:
        self.write_text("docs/readme.md", "# 文档")
        self.write_text("src/app.py", "print('app')")
        self.write_text("src/app.js", "console.log('app')")

        entries = scan_source_files(self.root, include_patterns=["*.md", "*.py"])

        relative_paths = [entry.relative_path for entry in entries]

        self.assertEqual(relative_paths, ["docs/readme.md", "src/app.py"])

    def test_scan_source_files_respects_exclude_patterns(self) -> None:
        self.write_text("docs/readme.md", "# 文档")
        self.write_text("tests/test_app.py", "def test_ok(): pass")
        self.write_text("src/error.log", "error")

        entries = scan_source_files(
            self.root,
            exclude_patterns=["tests/*", "*.log"],
        )

        relative_paths = [entry.relative_path for entry in entries]

        self.assertEqual(relative_paths, ["docs/readme.md"])

    def test_scan_source_files_skips_non_text_suffixes(self) -> None:
        self.write_bytes("assets/logo.png", b"\x89PNG\r\n\x1a\n")
        self.write_text("notes/todo.txt", "待办")

        entries = scan_source_files(self.root)

        relative_paths = [entry.relative_path for entry in entries]

        self.assertEqual(relative_paths, ["notes/todo.txt"])

    def test_scan_source_files_ignores_generated_output_file(self) -> None:
        self.write_text("PACKED_CONTEXT.md", "# 旧输出")
        self.write_text("src/main.py", "print('ok')")

        entries = scan_source_files(self.root)

        relative_paths = [entry.relative_path for entry in entries]

        self.assertEqual(relative_paths, ["src/main.py"])
