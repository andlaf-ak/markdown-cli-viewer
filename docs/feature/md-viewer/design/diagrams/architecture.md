# MD-Viewer: Architecture Diagrams

**Version**: 1.0
**Date**: 2026-02-13
**Wave**: DESIGN

---

## 1. C4 Context Diagram

Shows the system boundary and external actors/systems.

```mermaid
C4Context
    title MD-Viewer - System Context

    Person(user, "Developer", "Runs md-viewer from the command line to preview Markdown files")

    System(mdviewer, "MD-Viewer", "Desktop application that renders a Markdown file in a GUI window")

    System_Ext(filesystem, "File System", "macOS filesystem containing .md files")

    Rel(user, mdviewer, "Invokes via CLI", "md-viewer <file.md>")
    Rel(mdviewer, filesystem, "Reads", "Markdown file content")
    Rel(mdviewer, user, "Displays", "Rendered Markdown in desktop window")
```

---

## 2. Component Diagram

Shows internal modules and their relationships within the md-viewer application.

```mermaid
graph TB
    subgraph "md-viewer application"
        MAIN["main.py<br/><i>Entry point & wiring</i>"]
        CLI["cli.py<br/><i>Argument parsing<br/>& validation</i>"]
        RENDERER["renderer.py<br/><i>Markdown to HTML<br/>conversion</i>"]
        VIEWER["viewer.py<br/><i>Qt window<br/>display</i>"]
        STYLES["styles.py<br/><i>CSS stylesheet</i>"]
    end

    subgraph "External Dependencies"
        MDIT["markdown-it-py<br/><i>Markdown parser</i>"]
        PYSIDE["PySide6<br/><i>Qt GUI framework</i>"]
        STDLIB["Python stdlib<br/><i>sys, os, pathlib</i>"]
    end

    subgraph "External Systems"
        FS["File System"]
        USER["Developer"]
    end

    USER -->|"sys.argv"| MAIN
    MAIN --> CLI
    MAIN --> RENDERER
    MAIN --> VIEWER
    RENDERER --> STYLES
    CLI --> STDLIB
    CLI -->|"reads"| FS
    RENDERER --> MDIT
    VIEWER --> PYSIDE
    VIEWER -->|"displays to"| USER
```

---

## 3. Data Flow Diagram

Shows the complete data transformation pipeline from CLI invocation to window display.

```mermaid
flowchart TD
    START(["$ md-viewer README.md"])

    START --> PARSE["Parse sys.argv"]

    PARSE --> CHK1{"Argument<br/>present?"}
    CHK1 -->|No| E1["stderr: Usage: md-viewer <file.md><br/>exit(1)"]
    CHK1 -->|Yes| RESOLVE["Resolve file path"]

    RESOLVE --> CHK2{"File<br/>exists?"}
    CHK2 -->|No| E2["stderr: Error: File not found: ...<br/>exit(1)"]
    CHK2 -->|Yes| CHK3{"Valid .md<br/>extension?"}

    CHK3 -->|No| E3["stderr: Error: Not a Markdown file: ...<br/>exit(1)"]
    CHK3 -->|Yes| CHK4{"File<br/>readable?"}

    CHK4 -->|No| E4["stderr: Error: Cannot read file: ...<br/>exit(1)"]
    CHK4 -->|Yes| READ["Read file content<br/>(UTF-8 string)"]

    READ --> PARSE_MD["markdown-it-py<br/>Convert to HTML fragment"]

    PARSE_MD --> WRAP["Wrap HTML with<br/>document template + CSS"]

    WRAP --> QT_INIT["Initialize QApplication<br/>+ QWebEngineView"]

    QT_INIT --> DISPLAY["Display HTML in window<br/>Title: filename - MD Viewer<br/>Size: 900x700"]

    DISPLAY --> WAIT["Qt event loop<br/>(user reads content)"]

    WAIT --> CLOSE(["User closes window<br/>exit(0)"])

    style E1 fill:#f96,stroke:#333
    style E2 fill:#f96,stroke:#333
    style E3 fill:#f96,stroke:#333
    style E4 fill:#f96,stroke:#333
    style CLOSE fill:#6f6,stroke:#333
```

---

## 4. Module Dependency Diagram

Shows which module imports which, with dependency direction.

```mermaid
graph LR
    MAIN["main.py"] --> CLI["cli.py"]
    MAIN --> RENDERER["renderer.py"]
    MAIN --> VIEWER["viewer.py"]
    RENDERER --> STYLES["styles.py"]

    CLI -.->|"stdlib only"| STDLIB["sys, os, pathlib"]
    RENDERER -.->|"external"| MDIT["markdown-it-py"]
    VIEWER -.->|"external"| PYSIDE["PySide6"]

    style STDLIB fill:#ddd,stroke:#999
    style MDIT fill:#ddf,stroke:#99f
    style PYSIDE fill:#ddf,stroke:#99f
```

---

## 5. Error Path Sequence Diagram

Shows the timing of validation relative to GUI initialization.

```mermaid
sequenceDiagram
    participant User
    participant main.py
    participant cli.py
    participant renderer.py
    participant viewer.py

    User->>main.py: md-viewer README.md

    main.py->>cli.py: parse_and_validate(argv)

    Note over cli.py: Validation chain:<br/>1. arg present<br/>2. file exists<br/>3. valid extension<br/>4. file readable

    alt Validation fails
        cli.py-->>User: stderr message
        cli.py->>main.py: SystemExit(1)
        Note over main.py: No GUI initialized
    else Validation passes
        cli.py-->>main.py: (file_path, file_name, content)

        main.py->>renderer.py: render_markdown(content)
        renderer.py-->>main.py: html_document

        main.py->>viewer.py: show_window(html, title, base_url)
        Note over viewer.py: QApplication created here<br/>(after all validation)
        viewer.py-->>User: Window displayed

        User->>viewer.py: Closes window
        viewer.py-->>main.py: returns
        main.py->>main.py: sys.exit(0)
    end
```
