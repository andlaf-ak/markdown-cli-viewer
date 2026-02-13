# MD-Viewer: Architecture Design

**Version**: 1.0
**Date**: 2026-02-13
**Wave**: DESIGN

---

## 1. Architecture Style

**Minimal/flat** -- a single-process desktop application with a small number of modules wired together at the entry point. No layers, no service boundaries, no dependency injection framework. Modules communicate through direct function calls.

This is appropriate because:
- The application has a single responsibility (render one file, display, exit)
- There are only 4 logical concerns: CLI parsing, validation, Markdown rendering, window display
- A flat module structure is the simplest thing that works and remains testable

---

## 2. Module Breakdown

| Module | Responsibility |
|---|---|
| `main.py` | Entry point. Wires modules together: parse args, validate, read file, render, display. Handles top-level error routing. |
| `cli.py` | Parses command-line arguments. Validates: argument present, file exists, extension valid, file readable. Returns validated file path and content, or raises structured errors. |
| `renderer.py` | Converts Markdown text to a complete HTML document (with embedded CSS). Pure function: string in, string out. |
| `viewer.py` | Creates and shows a PySide6/QWebEngineView window displaying HTML content. Blocks until window is closed. |
| `styles.py` | Contains the CSS stylesheet string used by the renderer to style the HTML output. Separated for maintainability. |

---

## 3. Data Flow

```
CLI invocation
    |
    v
main.py: entry point
    |
    v
cli.py: parse_and_validate(sys.argv)
    |
    +--[error]--> stderr message + sys.exit(1)
    |
    v
Returns: (file_path, file_name, file_content)
    |
    v
renderer.py: render_markdown(file_content) --> html_string
    |
    v
viewer.py: show_window(html_string, file_name) --> blocks until close
    |
    v
sys.exit(0)
```

### Validation Chain (inside cli.py)

Validation follows a strict sequential order. Each check runs only if the previous one passed. On first failure, the function writes to stderr and raises `SystemExit(1)`.

```
1. Argument present?     --> No: "Usage: md-viewer <file.md>"
2. File exists at path?  --> No: "Error: File not found: <path>"
3. Markdown extension?   --> No: "Error: Not a Markdown file: <file> (expected ...)"
4. File readable?        --> No: "Error: Cannot read file: <path>"
5. All passed            --> Return (file_path, file_name, file_content)
```

This validation chain executes entirely before any Qt/GUI initialization, satisfying AC-004-4 ("error raised before any GUI initialization").

---

## 4. Entry Point and Wiring

`main.py` is the composition root. It has no logic of its own -- it calls modules in sequence:

```
def main():
    file_path, file_name, content = parse_and_validate(sys.argv)
    html = render_markdown(content)
    show_window(html, file_name)
```

The `[project.scripts]` entry in `pyproject.toml` maps the `md-viewer` CLI command to `md_viewer.main:main`.

---

## 5. Error Handling Strategy

### Principle: Fail fast, fail before GUI

All error conditions are detected and reported before the Qt application is initialized. This means:
- No window flashes and disappears
- Errors go to stderr (where CLI users expect them)
- Exit code 1 signals failure to scripts and shell pipelines
- The Qt event loop is never started on error paths

### Error Message Format

| Condition | Message (stderr) | Exit Code |
|---|---|---|
| No argument | `Usage: md-viewer <file.md>` | 1 |
| File not found | `Error: File not found: <path>` | 1 |
| Wrong extension | `Error: Not a Markdown file: <file> (expected .md, .markdown, .mdown, or .mkd)` | 1 |
| Cannot read | `Error: Cannot read file: <path>` | 1 |
| Window closed | (none) | 0 |

### Error Propagation

- `cli.py` writes directly to `sys.stderr` and raises `SystemExit(1)` on validation failure
- `main.py` does not need try/except around validation -- `SystemExit` propagates naturally
- Unexpected exceptions (e.g., Qt crash) are left unhandled -- Python prints the traceback to stderr and exits with code 1 by default, which is the correct behavior for an unexpected error

---

## 6. Rendering Pipeline

```
Markdown text (string)
    |
    v
markdown-it-py parser (with table plugin)
    |
    v
HTML fragment (string)
    |
    v
Wrap in full HTML document with <style> tag (CSS from styles.py)
    |
    v
Complete HTML document (string)
    |
    v
QWebEngineView.setHtml(html, base_url)
```

The `base_url` is set to the directory containing the Markdown file. This allows relative image paths in the Markdown (e.g., `![diagram](./images/arch.png)`) to resolve correctly.

---

## 7. Window Behavior

- **Title**: `"<filename> - MD Viewer"` (e.g., "README.md - MD Viewer")
- **Default size**: 900x700 pixels (slightly larger than the 800x600 minimum in NFR-3 for comfortable reading)
- **Resizable**: Yes (default Qt behavior)
- **Scrollable**: Automatic via QWebEngineView (Chromium handles scroll)
- **Close behavior**: Closing the window exits the Qt event loop, control returns to `main()`, `sys.exit(0)` is called

---

## 8. Component Relationship Diagram

```mermaid
graph TD
    A[main.py<br/>Entry point & wiring] --> B[cli.py<br/>Argument parsing & validation]
    A --> C[renderer.py<br/>Markdown to HTML conversion]
    A --> D[viewer.py<br/>Qt window display]
    C --> E[styles.py<br/>CSS stylesheet]
    B -->|file_path, file_name, content| A
    C -->|html_string| A
    A -->|html_string, file_name| D
```

---

## 9. Data Flow Diagram

```mermaid
flowchart LR
    subgraph CLI
        ARG[sys.argv] --> PARSE[Parse args]
    end

    subgraph Validation
        PARSE --> V1{Arg present?}
        V1 -->|No| ERR1[stderr + exit 1]
        V1 -->|Yes| V2{File exists?}
        V2 -->|No| ERR2[stderr + exit 1]
        V2 -->|Yes| V3{Valid extension?}
        V3 -->|No| ERR3[stderr + exit 1]
        V3 -->|Yes| V4{Readable?}
        V4 -->|No| ERR4[stderr + exit 1]
        V4 -->|Yes| READ[Read file content]
    end

    subgraph Rendering
        READ --> MD[markdown-it-py<br/>parse to HTML]
        MD --> WRAP[Wrap with CSS]
    end

    subgraph Display
        WRAP --> WIN[QWebEngineView<br/>show window]
        WIN --> CLOSE[User closes window]
        CLOSE --> EXIT[sys.exit 0]
    end
```

---

## 10. Key Design Decisions

### ADR-001: Flat Module Structure Over Package Hierarchy

**Context**: The application has 4-5 concerns. A package hierarchy (e.g., `md_viewer.core.parser`, `md_viewer.ui.window`) adds navigational overhead without benefit at this scale.

**Decision**: Flat module layout under a single `md_viewer` package.

**Consequence**: If the application grows significantly (unlikely for a single-file viewer), modules can be reorganized into subpackages without changing the public API.

### ADR-002: Validation Before GUI Initialization

**Context**: Qt initialization (especially QWebEngineView) takes 200-400ms. Running it before validation wastes time on error paths and may flash a window.

**Decision**: All validation and file reading happens before `QApplication` is created.

**Consequence**: Error paths are fast (~50ms) and produce clean stderr output with no GUI artifacts.

### ADR-003: HTML Rendering Over Rich Text

**Context**: QWebEngineView renders full HTML+CSS (via Chromium). QTextBrowser renders a subset of HTML. The requirement for table rendering (AC-000-13) eliminates QTextBrowser.

**Decision**: Use QWebEngineView with Markdown converted to HTML + embedded CSS.

**Consequence**: Adds ~80MB to the installation (Chromium engine bundled with PySide6-QtWebEngine). Renders all Markdown elements faithfully, including tables, with full CSS control over typography.

### ADR-004: CSS Embedded in HTML Document

**Context**: The rendered HTML needs styling (fonts, colors, spacing). Options: external CSS file, inline styles, or embedded `<style>` tag.

**Decision**: Embed CSS via a `<style>` tag in the HTML `<head>`. CSS content lives in `styles.py` as a Python string constant.

**Consequence**: Single self-contained HTML document. No external file dependencies for styling. CSS is testable (string comparison) and editable in one place.
