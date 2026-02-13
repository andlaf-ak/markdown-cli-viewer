# MD-Viewer: Component Boundaries

**Version**: 1.0
**Date**: 2026-02-13
**Wave**: DESIGN

---

## Module Map

```
src/md_viewer/
    __init__.py        # Package marker (empty)
    main.py            # Entry point, composition root
    cli.py             # CLI argument parsing and input validation
    renderer.py        # Markdown-to-HTML conversion
    viewer.py          # Qt window creation and display
    styles.py          # CSS stylesheet constant
```

---

## 1. main.py -- Entry Point

**Responsibility**: Composition root. Wires all modules together in the correct order. Contains the `main()` function that `pyproject.toml` points to.

**Depends on**: `cli`, `renderer`, `viewer`

**Depended on by**: None (top of call chain)

**Public interface**:

```python
def main() -> None
```
- Called by the `md-viewer` CLI entry point
- Orchestrates: parse/validate -> render -> display
- Calls `sys.exit(0)` after window is closed

**Rules**:
- No business logic. Only sequencing calls to other modules.
- No try/except around validation (SystemExit propagates naturally).
- Qt application is created here, after validation succeeds.

---

## 2. cli.py -- Argument Parsing and Validation

**Responsibility**: Accepts raw `sys.argv`, validates input in strict order, returns validated data or exits with error.

**Depends on**: None (standard library only: `sys`, `os`, `pathlib`)

**Depended on by**: `main`

**Public interface**:

```python
def parse_and_validate(argv: list[str]) -> tuple[str, str, str]
```
- **Parameters**: `argv` -- the full `sys.argv` list (program name + arguments)
- **Returns**: `(file_path, file_name, file_content)` -- absolute path, basename, UTF-8 file content
- **Side effects**: On validation failure, writes to `sys.stderr` and raises `SystemExit(1)`

**Validation order** (sequential, first failure exits):

| Step | Check | Error message |
|---|---|---|
| 1 | `len(argv) < 2` | `Usage: md-viewer <file.md>` |
| 2 | File does not exist at resolved path | `Error: File not found: <path>` |
| 3 | Extension not in `.md`, `.markdown`, `.mdown`, `.mkd` (case-insensitive) | `Error: Not a Markdown file: <file> (expected .md, .markdown, .mdown, or .mkd)` |
| 4 | File not readable | `Error: Cannot read file: <path>` |

**Design notes**:
- Path argument is used as-is in error messages (preserves relative/absolute as user typed it)
- Extension check is case-insensitive (`.MD`, `.Md` are accepted)
- File content is read as UTF-8 during validation step 4 (combines readability check with content loading)
- This module has zero GUI dependencies -- fully testable without Qt

---

## 3. renderer.py -- Markdown to HTML Conversion

**Responsibility**: Converts a Markdown string into a complete, styled HTML document ready for display.

**Depends on**: `styles` (for CSS), `markdown-it-py` + `mdit-py-plugins` (external)

**Depended on by**: `main`

**Public interface**:

```python
def render_markdown(markdown_text: str) -> str
```
- **Parameters**: `markdown_text` -- raw Markdown content (UTF-8 string)
- **Returns**: Complete HTML document string (`<!DOCTYPE html>...</html>`) with embedded CSS
- **Side effects**: None (pure function)

**Design notes**:
- Uses markdown-it-py with the table plugin enabled
- Wraps the HTML fragment in a full document template with `<style>` from `styles.py`
- The HTML document includes a `<meta charset="utf-8">` tag
- Pure function: same input always produces same output. Highly testable.

---

## 4. viewer.py -- Qt Window Display

**Responsibility**: Creates a PySide6 application, opens a window with QWebEngineView, loads HTML content, and blocks until the window is closed.

**Depends on**: PySide6, PySide6-QtWebEngine (external)

**Depended on by**: `main`

**Public interface**:

```python
def show_window(html: str, title: str, base_url: str) -> None
```
- **Parameters**:
  - `html` -- complete HTML document to display
  - `title` -- window title string (e.g., "README.md - MD Viewer")
  - `base_url` -- directory URL for resolving relative image paths
- **Returns**: None (blocks until window is closed, then returns)
- **Side effects**: Creates QApplication, opens a window, runs the Qt event loop

**Design notes**:
- Creates `QApplication` internally (only module that touches Qt)
- Sets window size to 900x700 default
- Window is resizable (Qt default)
- Scroll is handled automatically by QWebEngineView
- When the user closes the window, `app.exec()` returns and the function returns

---

## 5. styles.py -- CSS Stylesheet

**Responsibility**: Provides the CSS stylesheet used to style rendered Markdown HTML.

**Depends on**: None

**Depended on by**: `renderer`

**Public interface**:

```python
STYLESHEET: str
```
- A string constant containing CSS rules for typography, headings, code blocks, tables, blockquotes, lists, and general layout.

**Design notes**:
- Separated from renderer.py for single-responsibility and ease of modification
- CSS targets standard HTML elements (h1-h6, p, pre, code, table, blockquote, ul, ol, hr)
- Designed for readable light-theme defaults (dark mode is out of scope for v1)

---

## Dependency Graph

```
main.py
  +-- cli.py           (stdlib only)
  +-- renderer.py
  |     +-- styles.py  (no deps)
  +-- viewer.py        (PySide6)
```

**Key property**: `cli.py` has zero external dependencies. It can be tested without installing PySide6 or markdown-it-py. This means the entire validation chain (4 of 5 user stories) is testable with only the standard library.

---

## Testability Summary

| Module | Test approach | GUI required? |
|---|---|---|
| `cli.py` | Unit test: pass mock `argv`, assert return values or SystemExit | No |
| `renderer.py` | Unit test: pass Markdown string, assert HTML output contains expected elements | No |
| `styles.py` | No test needed (string constant) | No |
| `viewer.py` | Integration test with pytest-qt (optional) | Yes |
| `main.py` | Integration test: end-to-end with subprocess or pytest-qt | Yes |
