"""这个文件集中放默认常量，避免规则分散后难以维护。"""

DEFAULT_OUTPUT_FILENAME = "PACKED_CONTEXT.md"
DEFAULT_IGNORED_FILENAMES = {
    DEFAULT_OUTPUT_FILENAME,
}

# 这些目录通常体积大、噪音多，默认忽略可以明显提升首版体验。
DEFAULT_IGNORED_DIRECTORIES = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
}

# 第一版只支持最常见的文本后缀，先保证稳定，再逐步扩展。
SUPPORTED_TEXT_SUFFIXES = {
    ".c",
    ".cpp",
    ".css",
    ".go",
    ".html",
    ".java",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".py",
    ".rb",
    ".rs",
    ".sh",
    ".sql",
    ".text",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}

# 这些文件虽然没有后缀，但开发者经常需要喂给大模型。
SUPPORTED_TEXT_FILENAMES = {
    "Dockerfile",
    "LICENSE",
    "Makefile",
    "README",
    "README.md",
}
