"""这个文件用于测试 Markdown 打包行为，保证输出结构和错误提示可依赖。"""

from pathlib import Path
import tempfile
import unittest

from llm_pack.packer import pack_directory


class PackerTests(unittest.TestCase):
    """这些测试聚焦用户真正会看到的最终结果。"""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.output_path = self.root / "PACKED_CONTEXT.md"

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

    def test_pack_directory_creates_markdown_output(self) -> None:
        self.write_text("README.md", "# 示例项目")
        self.write_text("src/main.py", "print('hello')")

        result = pack_directory(self.root, output_path=self.output_path)

        self.assertTrue(result.output_path.exists())
        self.assertEqual(result.included_file_count, 2)
        output_text = self.output_path.read_text(encoding="utf-8")
        self.assertIn("# 项目上下文包", output_text)
        self.assertIn("README.md", output_text)
        self.assertIn("src/main.py", output_text)
        self.assertIn("print('hello')", output_text)

    def test_pack_directory_skips_binary_files_and_reports_them(self) -> None:
        self.write_text("notes.txt", "文本")
        self.write_bytes("assets/logo.bin", b"\x00\x01\x02")

        result = pack_directory(self.root, output_path=self.output_path)

        output_text = self.output_path.read_text(encoding="utf-8")
        self.assertEqual(result.skipped_binary_count, 1)
        self.assertIn("assets/logo.bin", result.skipped_files)
        self.assertIn("跳过的文件", output_text)
        self.assertIn("assets/logo.bin", output_text)

    def test_pack_directory_truncates_content_when_max_chars_is_small(self) -> None:
        self.write_text("a.txt", "A" * 80)
        self.write_text("b.txt", "B" * 80)

        result = pack_directory(
            self.root,
            output_path=self.output_path,
            max_chars=100,
        )

        output_text = self.output_path.read_text(encoding="utf-8")
        self.assertTrue(result.was_truncated)
        self.assertIn("内容因长度限制被截断", output_text)
        self.assertIn("已达到字符上限", output_text)

    def test_pack_directory_raises_clear_error_for_empty_directory(self) -> None:
        with self.assertRaisesRegex(ValueError, "没有找到可打包的文本文件"):
            pack_directory(self.root, output_path=self.output_path)

    def test_pack_directory_respects_custom_exclude_patterns(self) -> None:
        self.write_text("docs/guide.md", "# 指南")
        self.write_text("tests/test_demo.py", "def test_ok(): pass")

        result = pack_directory(
            self.root,
            output_path=self.output_path,
            exclude_patterns=["tests/*"],
        )

        output_text = self.output_path.read_text(encoding="utf-8")
        self.assertEqual(result.included_file_count, 1)
        self.assertIn("docs/guide.md", output_text)
        self.assertNotIn("tests/test_demo.py", output_text)
