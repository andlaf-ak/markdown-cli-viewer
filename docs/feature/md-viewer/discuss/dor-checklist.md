# MD-Viewer: Definition of Ready Checklist

**Version**: 1.0
**Status**: CONFIRMED
**Date**: 2026-02-13
**Wave**: DISCOVER (discuss)

---

## DoR Validation per Story

### US-000: Walking Skeleton - CLI to Rendered Window

| # | DoR Item | Status | Evidence |
|---|---|---|---|
| 1 | Problem statement clear and in domain language | PASS | "Andrea finds it disruptive to leave his terminal context to preview Markdown rendering" - uses developer workflow language, not technical jargon |
| 2 | User/persona identified with specific characteristics | PASS | Andrea Laforgia, developer, CLI-centric workflow, macOS, reads Markdown daily |
| 3 | At least 3 domain examples with real data | PASS | 3 examples: short README from project root, long doc with absolute path, relative path from sibling dir - all with real paths |
| 4 | UAT scenarios in Given/When/Then (3-7) | PASS | 5 scenarios: render file, scroll long doc, resize window, close exits, render all elements |
| 5 | Acceptance criteria derived from UAT | PASS | 12 criteria each traceable to specific scenarios |
| 6 | Story right-sized (1-3 days, 3-7 scenarios) | PASS | 5 scenarios, estimated 2-3 days for walking skeleton (CLI + file read + window + Markdown render) |
| 7 | Technical notes identify constraints/dependencies | PASS | UTF-8 encoding noted, tech stack deferred to DESIGN wave |
| 8 | Dependencies resolved or tracked | PASS | No external dependencies. Tech stack decision is a tracked dependency for DESIGN wave |

**Result: PASS (8/8)**

---

### US-001: File Not Found Error

| # | DoR Item | Status | Evidence |
|---|---|---|---|
| 1 | Problem statement clear and in domain language | PASS | "Andrea mistypes a filename or runs the viewer in the wrong directory" - concrete developer scenario |
| 2 | User/persona identified with specific characteristics | PASS | Andrea, developer, may mistype paths, relies on exit codes for scripting |
| 3 | At least 3 domain examples with real data | PASS | 3 examples: mistyped filename, wrong directory, deleted file - all with realistic paths |
| 4 | UAT scenarios in Given/When/Then (3-7) | PASS | 3 scenarios: relative path not found, absolute path not found, directory instead of file |
| 5 | Acceptance criteria derived from UAT | PASS | 4 criteria covering error message, exit code, no window, path reporting |
| 6 | Story right-sized (1-3 days, 3-7 scenarios) | PASS | 3 scenarios, estimated <1 day (simple file existence check) |
| 7 | Technical notes identify constraints/dependencies | PASS | Path resolution before GUI init, error message format specified |
| 8 | Dependencies resolved or tracked | PASS | Depends on US-000 (CLI argument parsing), tracked |

**Result: PASS (8/8)**

---

### US-002: Invalid File Type Rejection

| # | DoR Item | Status | Evidence |
|---|---|---|---|
| 1 | Problem statement clear and in domain language | PASS | "Andrea accidentally passes a non-Markdown file" - specific mistake scenario |
| 2 | User/persona identified with specific characteristics | PASS | Andrea, developer, may tab-complete to wrong file |
| 3 | At least 3 domain examples with real data | PASS | 3 examples: JSON file rejected, .txt rejected, .markdown extension accepted |
| 4 | UAT scenarios in Given/When/Then (3-7) | PASS | 3 scenarios: non-MD rejected, alternate extension accepted, case-insensitive match |
| 5 | Acceptance criteria derived from UAT | PASS | 5 criteria covering rejection, error format, exit code, case-insensitivity, no window |
| 6 | Story right-sized (1-3 days, 3-7 scenarios) | PASS | 3 scenarios, estimated <1 day (extension string check) |
| 7 | Technical notes identify constraints/dependencies | PASS | Validation order specified (after file-exists check) |
| 8 | Dependencies resolved or tracked | PASS | Depends on US-000 and US-001 (validation order), tracked |

**Result: PASS (8/8)**

---

### US-003: No Argument Usage Message

| # | DoR Item | Status | Evidence |
|---|---|---|---|
| 1 | Problem statement clear and in domain language | PASS | "Andrea runs md-viewer with no arguments, perhaps forgot the filename" - everyday scenario |
| 2 | User/persona identified with specific characteristics | PASS | Andrea, developer, first-time or returning user, expects usage hint |
| 3 | At least 3 domain examples with real data | PASS | 3 examples: no arguments, flags only, scripting context with set -e |
| 4 | UAT scenarios in Given/When/Then (3-7) | PASS | 3 scenarios: no args shows usage, message on stderr, exit code 1 |
| 5 | Acceptance criteria derived from UAT | PASS | 4 criteria covering message text, exit code, no window, stderr output |
| 6 | Story right-sized (1-3 days, 3-7 scenarios) | PASS | 3 scenarios, estimated <0.5 day (argument count check) |
| 7 | Technical notes identify constraints/dependencies | PASS | Simplest help, validation order (first check) |
| 8 | Dependencies resolved or tracked | PASS | No dependencies beyond basic CLI setup from US-000 |

**Result: PASS (8/8)**

---

### US-004: Unreadable File Error

| # | DoR Item | Status | Evidence |
|---|---|---|---|
| 1 | Problem statement clear and in domain language | PASS | "Andrea points the viewer at a file that exists but cannot be read" - permission scenario |
| 2 | User/persona identified with specific characteristics | PASS | Andrea, developer, may encounter restricted files |
| 3 | At least 3 domain examples with real data | PASS | 3 examples: permission denied, locked file, symlink to unreadable |
| 4 | UAT scenarios in Given/When/Then (3-7) | PASS | 3 scenarios: permission denied, path in error message, readable file succeeds |
| 5 | Acceptance criteria derived from UAT | PASS | 4 criteria covering error message, exit code, no window, pre-GUI error |
| 6 | Story right-sized (1-3 days, 3-7 scenarios) | PASS | 3 scenarios, estimated <0.5 day (read permission check) |
| 7 | Technical notes identify constraints/dependencies | PASS | Validation order specified (after extension check) |
| 8 | Dependencies resolved or tracked | PASS | Depends on US-000, US-001, US-002 (validation order), tracked |

**Result: PASS (8/8)**

---

## Summary

| Story | DoR Status | Items Passed |
|---|---|---|
| US-000 Walking Skeleton | PASS | 8/8 |
| US-001 File Not Found | PASS | 8/8 |
| US-002 Invalid File Type | PASS | 8/8 |
| US-003 No Argument | PASS | 8/8 |
| US-004 Unreadable File | PASS | 8/8 |

**All stories pass Definition of Ready. Eligible for handoff to DESIGN wave.**

---

## Dependency Map

```
US-003 (No Argument)     -- no dependencies, first validation check
  |
  v
US-001 (File Not Found)  -- depends on argument parsing from US-000
  |
  v
US-002 (Invalid File Type) -- depends on file existence check from US-001
  |
  v
US-004 (Unreadable File) -- depends on extension check from US-002
  |
  v
US-000 (Walking Skeleton) -- full pipeline, depends on all validation stories
```

**Recommended implementation order**: US-000 first (establishes the pipeline), then US-003, US-001, US-002, US-004 (layering validation in order).

---

## Resolved Questions

All questions resolved during DISCUSS wave:

1. **File argument style**: Positional (`md-viewer README.md`) -- CONFIRMED
2. **Window behavior**: Static render, no live reload in v1 -- CONFIRMED
3. **Markdown depth**: Standard elements + tables -- CONFIRMED (tables added per user request)
4. **Error behavior**: CLI-style (stderr + exit code, no window) -- CONFIRMED
5. **Styling**: Clean light-theme defaults, no dark mode -- CONFIRMED
6. **Target OS**: macOS primary, cross-platform aspirational -- CONFIRMED
