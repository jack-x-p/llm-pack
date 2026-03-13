"""这个文件用于测试命令行入口，确保新用户第一次运行时反馈足够清楚。"""

from pathlib import Path
import contextlib
import io
import tempfile
import unittest

from llm_pack.cli import main


class CliTests(unittest.TestCase):
    """这些测试覆盖命令行成功和失败两条主路径。"""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def write_text(self, relative_path: str, content: str) -> None:
        file_path = self.root / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")

    def test_main_returns_zero_for_tree_command(self) -> None:
        self.write_text("src/main.py", "print('ok')")
        buffer = io.StringIO()

        with contextlib.redirect_stdout(buffer):
            exit_code = main(["tree", str(self.root)])

        output_text = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("src/", output_text)
        self.assertIn("main.py", output_text)

    def test_main_returns_non_zero_for_missing_path(self) -> None:
        missing_path = self.root / "missing"
        buffer = io.StringIO()

        with contextlib.redirect_stderr(buffer):
            exit_code = main(["pack", str(missing_path)])

        output_text = buffer.getvalue()
        self.assertEqual(exit_code, 1)
        self.assertIn("路径不存在", output_text)
