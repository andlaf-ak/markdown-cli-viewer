# MD-Viewer: User Stories

**Version**: 1.0
**Status**: CONFIRMED
**Date**: 2026-02-13
**Wave**: DISCOVER (discuss)

---

## US-000: Walking Skeleton - CLI to Rendered Window Pipeline

### Problem (The Pain)
Andrea Laforgia is a developer who reads Markdown files daily as part of his workflow.
He finds it disruptive to leave his terminal context to preview how a Markdown file renders -- current options require opening a browser, an IDE, or pushing to a remote service.

### Who (The User)
- Developer working from the command line on macOS
- Frequently reads README, CHANGELOG, and documentation files in Markdown
- Values speed and minimal context-switching

### Solution (What We Build)
A command-line tool that accepts a Markdown file path, opens a desktop window, and renders the Markdown content as formatted text. This walking skeleton validates the full pipeline: argument parsing, file reading, window creation, and Markdown rendering.

### Domain Examples

#### Example 1: Happy Path - Short README
Andrea is in `/Users/andrealaforgia/dev/md-viewer` and runs `md-viewer README.md`. A window titled "README.md - MD-Viewer" opens within 2 seconds. The window shows the README with headings in large bold text, bullet points properly indented, and code snippets in monospace font. Andrea reads the content, closes the window, and the process exits cleanly.

#### Example 2: Happy Path - Long Document with Absolute Path
Andrea runs `md-viewer /Users/andrealaforgia/docs/architecture-guide.md` from any directory. The window opens showing a 300-line architecture document. Andrea scrolls vertically through the full content. Headings, lists, code blocks, and blockquotes all render correctly. The window is resizable and content reflows when resized.

#### Example 3: Happy Path - Relative Path from Different Directory
Andrea is in `/Users/andrealaforgia/dev` and runs `md-viewer md-viewer/docs/guide.md`. The relative path resolves correctly and the guide renders in the viewer window.

### UAT Scenarios (BDD)

#### Scenario 1: Render a Markdown file from the command line
```
Given Andrea has a file "README.md" in "/Users/andrealaforgia/dev/md-viewer" containing a level-1 heading "# MD-Viewer", a paragraph, and a bullet list with 3 items
When Andrea runs "md-viewer README.md" from that directory
Then a window titled "README.md - MD-Viewer" appears within 2 seconds
And the heading "MD-Viewer" renders in large bold text
And the paragraph renders as body text
And the 3 bullet items render as an indented list
```

#### Scenario 2: Scroll through a long document
```
Given Andrea has a file "architecture.md" containing 300 lines of Markdown with 10 sections
When Andrea runs "md-viewer architecture.md"
Then the window opens showing the beginning of the document
And Andrea can scroll vertically to reach all 10 sections
And the last section is fully visible when scrolled to the bottom
```

#### Scenario 3: Resize the viewer window
```
Given Andrea has opened "README.md" in the viewer at the default window size
When Andrea resizes the window to a wider dimension
Then the rendered content reflows to use the available width
And no content is clipped or lost
```

#### Scenario 4: Close window exits process
```
Given Andrea has "README.md" open in the viewer
When Andrea closes the viewer window
Then the application process terminates
And the exit code is 0
```

#### Scenario 5: Render standard Markdown elements
```
Given Andrea has a file "elements.md" containing:
  - A level-2 heading "## Setup"
  - Bold text "**important**"
  - Italic text "*note*"
  - An inline code span "`config.yml`"
  - A fenced code block with 5 lines
  - A blockquote "> Remember this"
  - An ordered list with 3 items
  - A table with 3 columns and 2 data rows
When Andrea runs "md-viewer elements.md"
Then the heading renders at heading-2 size
And bold text renders in bold weight
And italic text renders in italic style
And inline code renders in monospace font
And the code block renders in a distinct monospace block
And the blockquote renders with visual indentation
And the ordered list renders with sequential numbers
And the table renders with visible headers and aligned columns
```

### Acceptance Criteria
- [ ] Running `md-viewer <file.md>` opens a desktop window displaying rendered Markdown
- [ ] The window appears within 2 seconds of invocation
- [ ] Headings (h1-h6), bold, italic, inline code, code blocks, lists, blockquotes, tables, and horizontal rules render correctly
- [ ] Long documents are scrollable vertically
- [ ] The window is resizable and content reflows
- [ ] Closing the window terminates the application with exit code 0
- [ ] The window title includes the filename

### Technical Notes
- This is the walking skeleton: validates the full vertical slice from CLI to rendered output
- Technology stack to be decided in DESIGN wave
- File reading should handle UTF-8 encoding

---

## US-001: File Not Found Error

### Problem (The Pain)
Andrea Laforgia sometimes mistypes a filename or runs the viewer in the wrong directory.
He finds it confusing when a tool fails silently or shows a cryptic error instead of telling him plainly what went wrong.

### Who (The User)
- Developer who may mistype paths or run commands from unexpected directories
- Expects clear, actionable error messages on stderr
- Works in a terminal and relies on exit codes for scripting

### Solution (What We Build)
When the specified file does not exist, the application prints a clear error to stderr identifying the missing file and exits with code 1. No window is opened.

### Domain Examples

#### Example 1: Mistyped filename
Andrea runs `md-viewer READM.md` (typo). Stderr shows: `Error: File not found: READM.md`. Exit code is 1. No window opens.

#### Example 2: Wrong directory
Andrea is in `/Users/andrealaforgia/dev` and runs `md-viewer README.md`, but README.md only exists inside the `md-viewer` subdirectory. Stderr shows: `Error: File not found: README.md`. Exit code is 1.

#### Example 3: Deleted file
Andrea runs `md-viewer /tmp/draft-notes.md` but the file was deleted an hour ago. Stderr shows: `Error: File not found: /tmp/draft-notes.md`. Exit code is 1.

### UAT Scenarios (BDD)

#### Scenario 1: File does not exist - relative path
```
Given there is no file named "READM.md" in the current directory
When Andrea runs "md-viewer READM.md"
Then stderr shows "Error: File not found: READM.md"
And the exit code is 1
And no window opens
```

#### Scenario 2: File does not exist - absolute path
```
Given there is no file at "/tmp/draft-notes.md"
When Andrea runs "md-viewer /tmp/draft-notes.md"
Then stderr shows "Error: File not found: /tmp/draft-notes.md"
And the exit code is 1
And no window opens
```

#### Scenario 3: Directory provided instead of file
```
Given "/Users/andrealaforgia/dev/md-viewer/docs" is a directory, not a file
When Andrea runs "md-viewer docs"
Then stderr shows "Error: File not found: docs" or "Error: Not a file: docs"
And the exit code is 1
And no window opens
```

### Acceptance Criteria
- [ ] Non-existent file paths produce a clear error message on stderr naming the file
- [ ] Exit code is 1 when the file is not found
- [ ] No window opens when the file is not found
- [ ] Both relative and absolute paths are reported correctly in the error message

### Technical Notes
- Path resolution happens before any window/GUI initialization
- Error message format: `Error: File not found: <path-as-provided>`

---

## US-002: Invalid File Type Rejection

### Problem (The Pain)
Andrea Laforgia might accidentally pass a non-Markdown file to the viewer (e.g., a JSON config or a binary).
He finds it wasteful when a tool tries to render garbage instead of telling him immediately that the file type is wrong.

### Who (The User)
- Developer who may tab-complete to the wrong file
- Expects the tool to catch obvious mistakes before attempting rendering

### Solution (What We Build)
When the specified file does not have a recognized Markdown extension (.md, .markdown, .mdown, .mkd), the application prints a clear error to stderr and exits with code 1. No window is opened.

### Domain Examples

#### Example 1: JSON file
Andrea runs `md-viewer package.json`. Stderr shows: `Error: Not a Markdown file: package.json (expected .md, .markdown, .mdown, or .mkd)`. Exit code is 1.

#### Example 2: Plain text file
Andrea runs `md-viewer notes.txt`. Stderr shows: `Error: Not a Markdown file: notes.txt (expected .md, .markdown, .mdown, or .mkd)`. Exit code is 1.

#### Example 3: File with .markdown extension accepted
Andrea runs `md-viewer CONTRIBUTING.markdown`. The file is accepted and renders normally (no error).

### UAT Scenarios (BDD)

#### Scenario 1: Non-Markdown extension rejected
```
Given Andrea has a file "config.json" in the current directory
When Andrea runs "md-viewer config.json"
Then stderr shows "Error: Not a Markdown file: config.json (expected .md, .markdown, .mdown, or .mkd)"
And the exit code is 1
And no window opens
```

#### Scenario 2: Alternate Markdown extension accepted
```
Given Andrea has a file "CONTRIBUTING.markdown" in the current directory
When Andrea runs "md-viewer CONTRIBUTING.markdown"
Then the file renders in the viewer window without error
```

#### Scenario 3: Case-insensitive extension matching
```
Given Andrea has a file "NOTES.MD" (uppercase extension) in the current directory
When Andrea runs "md-viewer NOTES.MD"
Then the file renders in the viewer window without error
```

### Acceptance Criteria
- [ ] Files without .md, .markdown, .mdown, or .mkd extension are rejected with a clear error
- [ ] Error message names the file and lists accepted extensions
- [ ] Exit code is 1 for rejected files
- [ ] Extension matching is case-insensitive (.MD, .Md are accepted)
- [ ] No window opens for rejected files

### Technical Notes
- Extension check happens after file-exists check (FR-4 before FR-5)
- Validation order: (1) argument present, (2) file exists, (3) extension valid, (4) file readable

---

## US-003: No Argument Usage Message

### Problem (The Pain)
Andrea Laforgia runs `md-viewer` with no arguments -- perhaps he forgot the filename, or he wants to check how to use the tool.
He finds it unhelpful when a tool crashes with a stack trace instead of showing simple usage instructions.

### Who (The User)
- Developer using the tool for the first time or after a break
- Expects a concise usage hint when invoked incorrectly

### Solution (What We Build)
When no file argument is provided, the application prints a usage message to stderr and exits with code 1.

### Domain Examples

#### Example 1: No arguments at all
Andrea runs `md-viewer`. Stderr shows: `Usage: md-viewer <file.md>`. Exit code is 1.

#### Example 2: Only flags (no positional argument)
Andrea runs `md-viewer --help` (if flags are supported, show help; otherwise treat as missing argument). For v1 walking skeleton, any invocation without a positional file path shows the usage message.

#### Example 3: Scripting context
Andrea uses `md-viewer` in a shell script with `set -e`. The non-zero exit code correctly halts the script, and the usage message is visible in the script's stderr log.

### UAT Scenarios (BDD)

#### Scenario 1: No arguments provided
```
Given Andrea's terminal is open
When Andrea runs "md-viewer" with no arguments
Then stderr shows "Usage: md-viewer <file.md>"
And the exit code is 1
And no window opens
```

#### Scenario 2: Usage message is on stderr, not stdout
```
Given Andrea's terminal is open
When Andrea runs "md-viewer" with no arguments and redirects stdout to /dev/null
Then the usage message is still visible (because it is on stderr)
```

#### Scenario 3: Exit code is non-zero
```
Given Andrea runs "md-viewer" with no arguments
When the process exits
Then the exit code is 1
```

### Acceptance Criteria
- [ ] No-argument invocation prints `Usage: md-viewer <file.md>` to stderr
- [ ] Exit code is 1
- [ ] No window opens
- [ ] Usage message goes to stderr, not stdout

### Technical Notes
- Simplest possible help: one-line usage. No need for elaborate --help pages in v1.
- Validation order: missing argument is checked first, before file existence.

---

## US-004: Unreadable File Error

### Problem (The Pain)
Andrea Laforgia points the viewer at a file that exists but cannot be read (permission denied, locked by another process).
He finds it frustrating when a tool hangs or shows an uninformative error for permission issues.

### Who (The User)
- Developer who may encounter files owned by root or with restricted permissions
- Expects the tool to fail fast with a clear explanation

### Solution (What We Build)
When the specified file exists but cannot be read, the application prints a clear error to stderr and exits with code 1. No window is opened.

### Domain Examples

#### Example 1: Permission denied
Andrea runs `md-viewer /etc/shadow.md` (a file with 000 permissions). Stderr shows: `Error: Cannot read file: /etc/shadow.md`. Exit code is 1.

#### Example 2: File locked (OS-specific)
Andrea runs `md-viewer locked-doc.md` where the file is locked by another process. Stderr shows: `Error: Cannot read file: locked-doc.md`. Exit code is 1.

#### Example 3: Symlink to unreadable target
Andrea runs `md-viewer link-to-secret.md` which is a symlink pointing to an unreadable file. Stderr shows: `Error: Cannot read file: link-to-secret.md`. Exit code is 1.

### UAT Scenarios (BDD)

#### Scenario 1: Permission denied on file
```
Given there is a file "restricted.md" with no read permission for Andrea
When Andrea runs "md-viewer restricted.md"
Then stderr shows "Error: Cannot read file: restricted.md"
And the exit code is 1
And no window opens
```

#### Scenario 2: Error message includes the path as provided
```
Given there is an unreadable file at "/etc/secret.md"
When Andrea runs "md-viewer /etc/secret.md"
Then stderr shows "Error: Cannot read file: /etc/secret.md"
```

#### Scenario 3: Readable file succeeds (positive confirmation)
```
Given Andrea has a readable file "README.md" in the current directory
When Andrea runs "md-viewer README.md"
Then no error message appears on stderr
And the file renders in the viewer window
```

### Acceptance Criteria
- [ ] Unreadable files produce `Error: Cannot read file: <path>` on stderr
- [ ] Exit code is 1 for unreadable files
- [ ] No window opens for unreadable files
- [ ] Error occurs before any GUI initialization

### Technical Notes
- Read check happens after extension validation
- Full validation order: (1) argument present, (2) file exists, (3) extension valid, (4) file readable
