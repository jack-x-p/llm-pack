# llm-pack

> Turn messy code and notes into clean LLM-ready Markdown.  
> 把杂乱代码和笔记整理成适合大模型使用的整洁 Markdown。

`llm-pack` 是一个尽量简单、但足够实用的命令行工具。你给它一个本地目录，它会自动忽略常见噪音目录，读取常见文本文件，并输出一个结构稳定的 `PACKED_CONTEXT.md`，方便直接喂给 ChatGPT、Claude、Gemini 或 Ollama。

## Why / 为什么做它

很多人在用大模型辅助写代码、写文档、做研究时，都会遇到同一个问题：

- 代码散在多个文件里
- 说明文档分布在不同目录
- 手工复制粘贴很慢，而且容易漏文件
- 上下文过长时，不知道该先保留什么

`llm-pack` 的第一版只解决这一件事：先把上下文整理干净，再交给模型。

## Features / 当前特性

- Pack local code and notes into one clean Markdown file
- Support common text files such as `.md` `.txt` `.py` `.js` `.ts` `.json`
- Ignore noisy directories like `.git` `node_modules` `dist` `build` `.venv` by default
- Generate a stable `PACKED_CONTEXT.md`
- Support `--include` and `--exclude`
- Support `--max-chars` to control context length
- Preview the project tree with `tree`

对应中文说明：

- 把本地代码和笔记打包成一个整洁的 Markdown 文件
- 支持常见文本文件，例如 `.md` `.txt` `.py` `.js` `.ts` `.json`
- 默认忽略 `.git` `node_modules` `dist` `build` `.venv` 等噪音目录
- 生成固定结构的 `PACKED_CONTEXT.md`
- 支持 `--include` 和 `--exclude` 过滤规则
- 支持 `--max-chars` 限制总字符数
- 支持 `tree` 命令预览会被打包的目录树

## Quick Start / 快速开始

### 方式一：本地开发直接运行

```powershell
cd C:\Users\opst\llm-pack
$env:PYTHONPATH = "src"
python -m llm_pack version
```

### 方式二：安装为命令

```powershell
cd C:\Users\opst\llm-pack
pip install -e .
llm-pack version
```

### 最小示例

先看目录树：

```powershell
llm-pack tree .\examples\demo_project
```

再打包：

```powershell
llm-pack pack .\examples\demo_project
```

限制总长度：

```powershell
llm-pack pack .\examples\demo_project --max-chars 2000
```

只打包 Markdown 和 Python：

```powershell
llm-pack pack .\examples\demo_project --include "*.md" --include "*.py"
```

排除测试目录：

```powershell
llm-pack pack .\examples\demo_project --exclude "tests/*"
```

## Output / 输出结构

生成的 `PACKED_CONTEXT.md` 固定包含 4 个部分：

1. 项目概览
2. 目录树
3. 文件内容
4. 打包统计

这样做的原因很简单：结构稳定后，AI 更容易理解上下文，你也更容易肉眼检查结果。

## Demo Project / 示例目录

仓库里自带一个最小示例项目：

```text
examples/demo_project/
├── README.md
├── docs/
│   └── prompt-notes.md
└── src/
    └── main.py
```

## Good For / 适合谁

- Developers who want to feed local code into AI quickly
- People who want to turn notes and scripts into one clean context pack
- Users working with ChatGPT, Claude, Gemini, or Ollama

对应中文说明：

- 需要把本地代码快速喂给 AI 的开发者
- 想把笔记和脚本整理成统一上下文的人
- 正在使用 ChatGPT、Claude、Gemini 或 Ollama 的用户

## Roadmap

- Support web page capture / 支持网页内容抓取
- Support PDF text extraction / 支持 PDF 文本提取
- Support JSON output / 支持输出 JSON
- Support clipboard input / 支持剪贴板输入
- Support Ollama prompt templates / 支持 Ollama 提示词模板

## Release Copy / 首发文案

仓库名建议：

```text
llm-pack
```

GitHub Description 建议：

```text
Turn messy code and notes into clean LLM-ready Markdown. 把杂乱代码和笔记整理成适合大模型使用的整洁 Markdown。
```

GitHub Topics 建议：

```text
llm
ai
cli
markdown
developer-tools
ollama
prompt-engineering
context-management
python
```

## Development / 开发与测试

```powershell
cd C:\Users\opst\llm-pack
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

## Design Principles / 设计原则

- 先保证能跑，再逐步扩展
- 先保证规则简单，再考虑高级玩法
- 先服务真实工作流，再追求功能数量
