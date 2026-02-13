# MD-Viewer: Requirements Document

**Version**: 1.0
**Status**: CONFIRMED
**Date**: 2026-02-13
**Wave**: DISCOVER (discuss)

---

## 1. Problem Statement

Andrea, a developer, frequently works with Markdown files (READMEs, documentation, notes) and wants to quickly preview how they render without opening a browser, launching a full IDE, or pushing to a remote service. The current workflow involves either reading raw Markdown syntax in a terminal or context-switching to a heavy application. A lightweight, single-purpose desktop viewer launched from the command line would eliminate this friction.

## 2. Stakeholders

| Stakeholder | Role | Interest |
|---|---|---|
| Andrea Laforgia | Primary user / developer | Quick Markdown preview from CLI workflow |

## 3. Business Goal

Provide a zero-friction path from command line to rendered Markdown in a desktop window, optimized for a single-file, read-and-close workflow.

## 4. Functional Requirements

### FR-1: CLI Invocation
The application accepts a file path as a positional command-line argument and uses it as the Markdown source to render.

**Domain Examples**:
- Andrea runs `md-viewer README.md` from the project root and sees the rendered README.
- Andrea runs `md-viewer /Users/andrealaforgia/dev/md-viewer/docs/guide.md` using an absolute path.
- Andrea runs `md-viewer ../other-project/CHANGELOG.md` using a relative path from a sibling directory.

### FR-2: Window Display
The application opens a desktop window displaying the rendered Markdown content. The window is scrollable if content exceeds the visible area.

**Domain Examples**:
- Andrea opens a short 20-line README and sees it fully rendered in the window without scrolling.
- Andrea opens a long 500-line architecture document and can scroll vertically through the full content.
- Andrea resizes the window and the content reflows to fit the new width.

### FR-3: Markdown Rendering
The application converts Markdown syntax to formatted visual output supporting standard Markdown elements.

**Supported elements**:
- Headings (h1 through h6)
- Paragraphs and line breaks
- Bold, italic, and inline code
- Ordered and unordered lists (including nested)
- Fenced code blocks (with syntax indication preserved)
- Links (displayed as styled text; clickable behavior optional)
- Images (rendered inline if path is accessible)
- Horizontal rules
- Blockquotes
- Tables (header row, alignment, body rows)

### FR-4: Error Handling - File Not Found
When the specified file does not exist, the application prints a clear error message to stderr and exits with a non-zero exit code. No window is opened.

**Domain Examples**:
- Andrea runs `md-viewer nonexistent.md` and sees: `Error: File not found: nonexistent.md` on stderr. Exit code is 1.
- Andrea runs `md-viewer /tmp/deleted-file.md` for a recently deleted file and gets the same behavior.

### FR-5: Error Handling - Not a Markdown File
When the specified file does not have a Markdown extension (.md, .markdown, .mdown, .mkd), the application prints a warning to stderr and exits with a non-zero exit code.

**Domain Examples**:
- Andrea accidentally runs `md-viewer config.json` and sees: `Error: Not a Markdown file: config.json (expected .md, .markdown, .mdown, or .mkd)` on stderr. Exit code is 1.
- Andrea runs `md-viewer notes.txt` with a plain text file and gets the same rejection.

### FR-6: Error Handling - No Argument
When no file argument is provided, the application prints a usage message to stderr and exits with a non-zero exit code.

**Domain Examples**:
- Andrea runs `md-viewer` with no arguments and sees: `Usage: md-viewer <file.md>` on stderr. Exit code is 1.

### FR-7: Error Handling - Unreadable File
When the specified file exists but cannot be read (permissions issue), the application prints a clear error message to stderr and exits with a non-zero exit code.

**Domain Examples**:
- Andrea runs `md-viewer /etc/shadow.md` (a file with restricted permissions) and sees: `Error: Cannot read file: /etc/shadow.md` on stderr. Exit code is 1.

### FR-8: Window Close Exits Application
When Andrea closes the viewer window, the application process terminates cleanly with exit code 0.

## 5. Non-Functional Requirements

### NFR-1: Startup Time
The window with rendered content appears within 2 seconds of command invocation on a modern machine (SSD, 8GB+ RAM).

### NFR-2: Rendering Fidelity
Rendered output is visually clean with readable typography: appropriate font sizes for heading hierarchy, monospace font for code blocks, proper indentation for lists and blockquotes.

### NFR-3: Default Window Size
The window opens at a reasonable default size (approximately 800x600 pixels or adapted to content) and is resizable.

### NFR-4: Technology Agnosticism
Requirements are expressed in terms of observable user outcomes. Technology stack (Java/JavaFX, Python/Qt, Electron, etc.) is decided in the DESIGN wave.

### NFR-5: Cross-Platform Aspiration
The application should work on macOS (primary). Linux and Windows support is desirable but not a hard constraint for v1.

### NFR-6: Clean Process Lifecycle
The application opens one window, renders one file, and exits when the window is closed. No background processes, no system tray, no daemon mode.

## 6. Out of Scope (v1)

- Multiple file support / tabbed interface
- Live reload / file watching
- Editing capabilities
- Export to PDF or HTML
- Math/LaTeX rendering
- Syntax highlighting within fenced code blocks (nice-to-have, not required)
- Dark mode / theme switching
- Printing support
- Drag-and-drop file opening
- File picker dialog
