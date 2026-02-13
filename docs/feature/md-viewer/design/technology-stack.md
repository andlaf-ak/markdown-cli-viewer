# MD-Viewer: Technology Stack

**Version**: 1.0
**Date**: 2026-02-13
**Wave**: DESIGN

---

## 1. Python Version

**Decision**: Python 3.10+

**Rationale**: 3.10 introduced structural pattern matching and improved error messages. 3.10 is the oldest version still receiving security updates. No features in this project require 3.11+ (ExceptionGroup, tomllib) or 3.12+ (perf improvements). Targeting 3.10+ maximizes compatibility on macOS systems without sacrificing modern Python idioms.

---

## 2. GUI Toolkit

### Candidates Evaluated

| Criterion | PySide6 | PyQt6 | tkinter |
|---|---|---|---|
| License | LGPL-3.0 (free, no restrictions) | GPL-3.0 (viral) or commercial ($550/yr) | PSF (bundled with Python) |
| Markdown rendering quality | High (QWebEngineView renders full HTML+CSS) | High (same as PySide6) | Poor (tkhtmlview is limited, no tables) |
| Table support | Full (via HTML rendering) | Full (via HTML rendering) | Partial at best |
| Installation weight | ~80MB (includes Chromium for WebEngine) | ~80MB (same) | 0MB (bundled) |
| Startup time | ~0.5-1s with QWebEngineView | ~0.5-1s | ~0.2s |
| Cross-platform | macOS, Linux, Windows | macOS, Linux, Windows | macOS, Linux, Windows |
| API quality | Pythonic, well-documented | Same API, different bindings | Dated, callback-heavy |
| Community/maintenance | Maintained by Qt Company | Maintained by Riverbank Computing | Part of CPython |

### Decision: PySide6

**Primary reasons**:
1. **License**: LGPL-3.0 is open-source-friendly with no viral constraints on the application. PyQt6's GPL-3.0 would force the entire application to be GPL or require a paid license.
2. **Rendering fidelity**: The requirement for tables (GFM), code blocks with distinct styling, and proper heading hierarchy rules out tkinter. tkinter's HTML rendering (via tkhtmlview) cannot reliably render tables or styled HTML.
3. **Qt Company backing**: PySide6 is the official Python binding maintained by the Qt Company itself.

**Rendering approach**: Use `QWebEngineView` to display Markdown converted to HTML with an embedded CSS stylesheet. This gives full control over typography and handles all Markdown elements including tables.

**Rejected alternative -- QTextBrowser**: Lighter weight (no Chromium dependency) but limited HTML/CSS support. Specifically, `QTextBrowser` does not support `<table>` styling, flexbox, or modern CSS. Since tables are a hard requirement (AC-000-13), QTextBrowser is insufficient.

**Rejected alternative -- tkinter**: Zero-dependency advantage is outweighed by inability to render tables and styled Markdown reliably. The tkhtmlview library is unmaintained and does not support GFM tables.

### Startup Time Consideration

QWebEngineView loads a Chromium instance, which adds ~200-400ms to startup. Total pipeline (Python init + Qt init + WebEngine init + file read + parse + render) fits within the 2-second NFR on modern hardware. Measured baseline should be validated during implementation.

---

## 3. Markdown Parsing Library

### Candidates Evaluated

| Criterion | markdown-it-py | mistune | markdown (std) | commonmark |
|---|---|---|---|---|
| License | MIT | BSD-3-Clause | BSD-3-Clause | BSD-3-Clause |
| GFM tables | Yes (plugin) | Yes (built-in v3) | Yes (extension) | No |
| Extensibility | Plugin architecture | Renderer override | Extension registry | Limited |
| Performance | Fast | Very fast | Moderate | Moderate |
| Maintenance | Active | Active | Active | Archived |
| CommonMark compliance | Full | Partial | Partial | Full |

### Decision: markdown-it-py

**Primary reasons**:
1. **GFM table support** via the `mdit-py-plugins` package (tables plugin) or the `markdown-it-tables` plugin. Tables are a hard requirement.
2. **CommonMark compliance**: Produces predictable, standards-compliant output.
3. **MIT license**: Maximally permissive.
4. **Active maintenance**: Regular releases, responsive maintainers.
5. **Plugin ecosystem**: If future extensions are needed (strikethrough, task lists), plugins exist.

**Rejected alternative -- mistune v3**: Fast and capable, but its v3 API is less mature and documentation is thinner. markdown-it-py has a larger community and proven plugin ecosystem.

**Rejected alternative -- markdown (stdlib-style)**: Works but requires discovering and configuring the `tables` extension separately. markdown-it-py's plugin model is cleaner.

**Rejected alternative -- commonmark**: Archived/unmaintained. Does not support GFM tables.

---

## 4. Packaging and CLI Entry Point

**Decision**: `pyproject.toml` with `[project.scripts]` entry point

```toml
[project.scripts]
md-viewer = "md_viewer.main:main"
```

After `pip install -e .` or `pip install .`, the `md-viewer` command is available on PATH.

**Build backend**: `hatchling` (lightweight, PEP 517 compliant, MIT license).

**Rationale**: pyproject.toml is the modern Python packaging standard (PEP 621). Hatchling is simpler than setuptools for a small project and requires no setup.cfg or setup.py.

---

## 5. Testing

**Decision**: pytest

- **License**: MIT
- **Rationale**: De facto standard for Python testing. Minimal boilerplate, rich assertion introspection, fixture system for managing test state.
- **GUI testing**: Qt widgets can be tested with `pytest-qt` (MIT license) for interaction-level tests if needed. Unit tests for validation and parsing require no GUI.

---

## 6. Dependency Management

**Decision**: pip + venv (standard toolchain)

**Rationale**: This is a small utility with 3 runtime dependencies (PySide6, markdown-it-py, mdit-py-plugins). Poetry/PDM/Hatch add complexity without proportional benefit. A `pyproject.toml` with pinned version ranges and a `requirements.txt` lock file is sufficient.

**Rejected alternative -- Poetry**: Adds a dependency manager dependency. Overkill for 3 packages.

---

## 7. Complete Dependency List

### Runtime

| Package | Version | License | Purpose |
|---|---|---|---|
| PySide6 | >=6.6,<7 | LGPL-3.0 | Qt GUI framework + QWebEngineView |
| markdown-it-py | >=3.0,<4 | MIT | Markdown to HTML conversion |
| mdit-py-plugins | >=0.4,<1 | MIT | GFM table plugin for markdown-it-py |

### Development

| Package | Version | License | Purpose |
|---|---|---|---|
| pytest | >=8.0 | MIT | Test framework |
| pytest-qt | >=4.3 | MIT | Qt widget testing (optional) |

---

## 8. Project Structure

```
md-viewer/
  pyproject.toml
  src/
    md_viewer/
      __init__.py
      main.py          # Entry point, wiring
      cli.py            # Argument parsing, validation
      renderer.py       # Markdown to HTML conversion
      viewer.py         # Qt window setup and display
      styles.py         # CSS stylesheet for rendered HTML
  tests/
    __init__.py
    test_cli.py
    test_renderer.py
  docs/
    ...
```

**Note**: Using `src/` layout per Python packaging best practice (prevents accidental imports from the working directory during development).
