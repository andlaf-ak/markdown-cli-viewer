# Experience Map: md-viewer

## Journey Flow

```
  [Terminal]                    [Desktop Window]

  $ md-viewer README.md
        |
        v
  +-- Resolve path ------+
  |   Validate file       |
  |   exists & readable   |
  +----------+------------+
             |
        (success)-----------> +-------------------------------+
             |                | README.md                 [x] |
        (error)               |-------------------------------|
             |                |                               |
             v                | # My Project                  |
  Print error to stderr       |                               |
  Exit code 1                 | A description of the project  |
                              | with **bold** and `code`.     |
                              |                               |
                              | ## Installation               |
                              |                               |
                              | ```bash                       |
                              | npm install my-project        |
                              | ```                           |
                              |                               |
                              | - Item one                    |
                              | - Item two                    |
                              |                               |
                              +-------------------------------+
                                        |
                                   (user closes)
                                        |
                                        v
                                   Exit code 0
```

## Touchpoints

| #  | Touchpoint       | Channel  | User Action              | System Response                     | Feeling        |
|----|------------------|----------|--------------------------|-------------------------------------|----------------|
| 1  | Launch           | Terminal | Types `md-viewer FILE`   | Validates input, opens window       | Confident      |
| 2  | View             | Window   | Reads rendered content   | Displays formatted Markdown         | Satisfied      |
| 3  | Close            | Window   | Closes window            | Process exits cleanly               | Neutral        |
| E1 | No argument      | Terminal | Types `md-viewer`        | Usage hint to stderr, exit 1        | Briefly guided |
| E2 | File not found   | Terminal | Types bad path           | Error message to stderr, exit 1     | Clearly informed |
| E3 | Unreadable file  | Terminal | Types restricted path    | Permission error to stderr, exit 1  | Clearly informed |

## Data Flow

```
CLI arg (string)
    |
    v
Resolve to absolute path --> file_path
    |
    v
Extract basename ----------> file_name --> Window title
    |
    v
Read file contents ---------> file_content
    |
    v
Parse Markdown to HTML -----> rendered_html --> Window body
```

## Quality Attributes

| Attribute       | Target                                                    |
|-----------------|-----------------------------------------------------------|
| Startup time    | Window visible in under 1 second                         |
| Rendering       | Standard Markdown (headings, lists, code, links, images)  |
| Window behavior | Resizable, scrollable, OS-native chrome                   |
| Error clarity   | Every error names the problem and implies the fix         |
| Exit behavior   | Clean exit on window close, no orphan processes           |

## Scope Boundaries

**In scope (walking skeleton):**
- Single file argument
- Render Markdown in a desktop window
- Basic error handling (no file, not found, not readable)

**Explicitly out of scope:**
- Multiple files / tabs
- Live reload / file watching
- Theme switching
- Export to PDF or HTML
- In-app editing
- Browser-based rendering
