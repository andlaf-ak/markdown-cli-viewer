# MD-Viewer: Consolidated Acceptance Criteria

**Version**: 1.0
**Status**: CONFIRMED
**Date**: 2026-02-13
**Wave**: DISCOVER (discuss)

---

## Validation Order

All input validation follows this strict sequence. Each step is checked only if the previous step passed:

1. Argument present (US-003)
2. File exists at path (US-001)
3. File has Markdown extension (US-002)
4. File is readable (US-004)
5. Render and display (US-000)

---

## US-000: Walking Skeleton - CLI to Rendered Window

| ID | Criterion | Derives From |
|---|---|---|
| AC-000-1 | Running `md-viewer <file.md>` opens a desktop window displaying rendered Markdown | Scenario 1 |
| AC-000-2 | The window appears within 2 seconds of invocation | Scenario 1, NFR-1 |
| AC-000-3 | Headings h1-h6 render with distinct sizes and bold weight | Scenario 5 |
| AC-000-4 | Bold, italic, and inline code render with correct styling | Scenario 5 |
| AC-000-5 | Fenced code blocks render in a distinct monospace block | Scenario 5 |
| AC-000-6 | Ordered and unordered lists render with proper markers and indentation | Scenario 5 |
| AC-000-7 | Blockquotes render with visual indentation | Scenario 5 |
| AC-000-8 | Horizontal rules render as visual separators | Scenario 5 |
| AC-000-13 | Tables render with visible headers and aligned columns | Scenario 5 |
| AC-000-9 | Long documents are scrollable vertically | Scenario 2 |
| AC-000-10 | The window is resizable and content reflows to fit | Scenario 3 |
| AC-000-11 | Closing the window terminates the application with exit code 0 | Scenario 4 |
| AC-000-12 | The window title includes the filename | Scenario 1 |

## US-001: File Not Found Error

| ID | Criterion | Derives From |
|---|---|---|
| AC-001-1 | Non-existent file path produces `Error: File not found: <path>` on stderr | Scenario 1, 2 |
| AC-001-2 | Exit code is 1 when file is not found | Scenario 1, 2 |
| AC-001-3 | No window opens when file is not found | Scenario 1, 2 |
| AC-001-4 | Both relative and absolute paths are reported correctly in the error | Scenario 1, 2 |

## US-002: Invalid File Type Rejection

| ID | Criterion | Derives From |
|---|---|---|
| AC-002-1 | Files without .md, .markdown, .mdown, or .mkd extension are rejected | Scenario 1 |
| AC-002-2 | Error message: `Error: Not a Markdown file: <file> (expected .md, .markdown, .mdown, or .mkd)` | Scenario 1 |
| AC-002-3 | Exit code is 1 for rejected file types | Scenario 1 |
| AC-002-4 | Extension matching is case-insensitive | Scenario 3 |
| AC-002-5 | No window opens for rejected file types | Scenario 1 |

## US-003: No Argument Usage Message

| ID | Criterion | Derives From |
|---|---|---|
| AC-003-1 | No-argument invocation prints `Usage: md-viewer <file.md>` to stderr | Scenario 1 |
| AC-003-2 | Exit code is 1 | Scenario 3 |
| AC-003-3 | No window opens | Scenario 1 |
| AC-003-4 | Usage message is on stderr, not stdout | Scenario 2 |

## US-004: Unreadable File Error

| ID | Criterion | Derives From |
|---|---|---|
| AC-004-1 | Unreadable file produces `Error: Cannot read file: <path>` on stderr | Scenario 1 |
| AC-004-2 | Exit code is 1 for unreadable files | Scenario 1 |
| AC-004-3 | No window opens for unreadable files | Scenario 1 |
| AC-004-4 | Error is raised before any GUI initialization | Scenario 1 |

---

## Summary

| Story | Criteria Count | Scenario Count |
|---|---|---|
| US-000 Walking Skeleton | 13 | 5 |
| US-001 File Not Found | 4 | 3 |
| US-002 Invalid File Type | 5 | 3 |
| US-003 No Argument | 4 | 3 |
| US-004 Unreadable File | 4 | 3 |
| **Total** | **30** | **17** |
