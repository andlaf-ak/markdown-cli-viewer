# UX Journey: View a Markdown File

## Journey Overview

| Field            | Value                                                        |
|------------------|--------------------------------------------------------------|
| Journey          | View a Markdown file                                         |
| Actor            | Developer / technical user                                   |
| Trigger          | User has a `.md` file they want to read in rendered form     |
| Success outcome  | Rendered Markdown displayed in a desktop window              |
| Emotional arc    | Intent --> Confidence --> Satisfaction                        |

## Happy Path

### Step 1: Launch

**User types:**
```
md-viewer README.md
```

**System responds:** Window opens within ~1 second displaying the rendered Markdown.

**Emotion:** Confident -- "That was instant, it just works."

**Shared artifacts produced:** `file_path` (resolved absolute path to the Markdown file).

---

### Step 2: View

**User sees:** A desktop window titled with the filename (e.g., "README.md"). The Markdown is rendered with:
- Headings with clear visual hierarchy
- Code blocks with distinct background
- Links visually distinct (underlined or colored)
- Lists, bold, italic rendered naturally

The window is resizable. Content scrolls if it exceeds the viewport.

**Emotion:** Satisfied -- "This is clean and readable."

**Shared artifacts consumed:** `file_path` (to read file content), `file_name` (for window title).

---

### Step 3: Close

**User action:** Closes the window (OS-native close button, or Cmd-Q / Alt-F4).

**System responds:** Process exits cleanly with exit code 0.

**Emotion:** Neutral -- no friction, no lingering process.

---

## Error Paths

### E1: No file argument provided

```
$ md-viewer
Error: No file specified.

Usage: md-viewer <file.md>
```

Exit code: 1. Emotion: Briefly corrected -- the message tells them exactly what to do.

### E2: File not found

```
$ md-viewer missing.md
Error: File not found: missing.md
```

Exit code: 1. Emotion: Clear -- no ambiguity about what went wrong.

### E3: File is not readable / not valid Markdown

If the file exists but cannot be read (permissions), show:

```
$ md-viewer secret.md
Error: Cannot read file: secret.md (permission denied)
```

Exit code: 1. If the file is readable but contains no valid Markdown (e.g., a binary file), render it as plain text -- do not crash. Degrade gracefully.

---

## Emotional Arc Summary

```
Step:    Launch ---------> View -----------> Close
Emotion: Confident         Satisfied          Neutral
         "Instant,         "Clean,            "Clean
          just works"       readable"          exit"
```

The arc is deliberately flat and positive. This is a utility tool -- the best UX is one the user barely notices because everything works exactly as expected.

## Shared Artifact Registry (Inline)

| Artifact     | Source               | Consumed By              |
|--------------|----------------------|--------------------------|
| `file_path`  | CLI argument (arg 1) | File reader, window title|
| `file_name`  | Derived from path    | Window title bar         |
| `file_content` | Read from disk     | Markdown renderer        |
| `rendered_html` | Markdown parser   | Window display           |

## CLI UX Notes

- Single positional argument. No flags needed for the walking skeleton.
- Future consideration (out of scope now): `--theme`, `--port` for browser mode, `--watch` for live reload. These are NOT part of this journey.
- Follow clig.dev: errors to stderr, exit codes meaningful (0 = success, 1 = user error).
