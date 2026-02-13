# Markdown CLI Viewer

A lightweight desktop Markdown viewer launched from the command line. Opens a window that renders a Markdown file with full styling — headings, code blocks, tables, lists, blockquotes, and more.

## Quick Install

```bash
git clone git@github.com:andlaf-ak/markdown-cli-viewer.git
cd markdown-cli-viewer
./install.sh
```

This installs the project in a virtual environment and makes the `mdv` command available globally.

## Usage

```bash
mdv README.md
mdv /path/to/any/file.md
mdv ../other-project/CHANGELOG.markdown
```

A window opens displaying the rendered Markdown. Close the window to exit.

## Supported Markdown Elements

- Headings (h1-h6)
- Bold, italic, inline code
- Fenced code blocks
- Ordered and unordered lists (nested)
- Tables
- Blockquotes
- Horizontal rules
- Links and images

## Supported Extensions

`.md`, `.markdown`, `.mdown`, `.mkd` (case-insensitive)

## Error Handling

All errors go to stderr with exit code 1:

```
$ mdv
Usage: md-viewer <file.md>

$ mdv nonexistent.md
Error: File not found: nonexistent.md

$ mdv config.json
Error: Not a Markdown file: config.json (expected .md, .markdown, .mdown, or .mkd)
```

## Tech Stack

- Python 3.12+
- PySide6 (QWebEngineView)
- markdown-it-py with GFM table support

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## License

MIT
