# Mutation Testing Report -- md-viewer

**Date:** 2026-02-13
**Method:** Manual mutation testing (targeted code mutations with automated test verification)
**Reason:** Cosmic-ray encountered compatibility issues with Python 3.14; manual approach provides equivalent rigor with more targeted mutations.

## Summary

| Module       | Mutations | Killed | Survived | Kill Rate | Assessment |
|--------------|-----------|--------|----------|-----------|------------|
| cli.py       | 17        | 17     | 0        | 100.0%    | PASS       |
| renderer.py  | 6         | 6      | 0        | 100.0%    | PASS       |
| **OVERALL**  | **23**    | **23** | **0**    | **100.0%**| **PASS**   |

**Threshold:** >= 80% kill rate = PASS, 70-80% = WARN, < 70% = FAIL

## cli.py -- Mutations (17/17 killed)

All 17 mutations targeting the 4 error paths and happy path in `parse_and_validate` were detected.

| ID       | Mutation                                                    | Result |
|----------|-------------------------------------------------------------|--------|
| CLI-M01  | Remove no-argument check (`args.file is None` -> `False`)  | KILLED |
| CLI-M02  | Negate file existence check (`not path.exists()` -> `path.exists()`) | KILLED |
| CLI-M03  | Change exit code for missing argument (1 -> 0)             | KILLED |
| CLI-M04  | Change exit code for file-not-found (1 -> 0)               | KILLED |
| CLI-M05  | Remove extension validation (condition -> `False`)          | KILLED |
| CLI-M06  | Remove `.md` from valid extensions set                      | KILLED |
| CLI-M07  | Remove `.lower()` from extension check (case-sensitive)     | KILLED |
| CLI-M08  | Change exit code for invalid extension (1 -> 0)            | KILLED |
| CLI-M09  | Remove error message for file-not-found (suppress print)   | KILLED |
| CLI-M10  | Redirect usage message to stdout instead of stderr          | KILLED |
| CLI-M11  | Remove `OSError` handling (remove try/except block)         | KILLED |
| CLI-M12  | Swap return values: file name and path reversed             | KILLED |
| CLI-M13  | Return empty string instead of file content                 | KILLED |
| CLI-M14  | Remove `path.resolve()` -- return non-absolute path         | KILLED |
| CLI-M15  | Change file encoding from utf-8 to ascii                    | KILLED |
| CLI-M16  | Invert extension check (`not in` -> `in`)                   | KILLED |
| CLI-M17  | Change exit code for unreadable file (1 -> 0)              | KILLED |

### Coverage by behavior

- **No-argument error path:** CLI-M01, CLI-M03, CLI-M10 -- all killed. Tests verify exit code, stderr content, and stdout silence.
- **File-not-found error path:** CLI-M02, CLI-M04, CLI-M09 -- all killed. Tests verify the guard condition, exit code, and error message presence.
- **Invalid extension error path:** CLI-M05, CLI-M06, CLI-M07, CLI-M08, CLI-M16 -- all killed. Tests verify the extension set, case-insensitivity, exit code, and guard logic.
- **Unreadable file error path:** CLI-M11, CLI-M17 -- all killed. Tests verify OSError handling and exit code.
- **Happy path (return values):** CLI-M12, CLI-M13, CLI-M14, CLI-M15 -- all killed. Tests verify absolute path, file name, file content, and UTF-8 encoding.

## renderer.py -- Mutations (6/6 killed)

All 6 mutations targeting the HTML document structure and markdown rendering were detected.

| ID       | Mutation                                           | Result |
|----------|----------------------------------------------------|--------|
| REN-M01  | Remove table plugin (`parser.enable("table")`)     | KILLED |
| REN-M02  | Return empty body (skip markdown rendering)        | KILLED |
| REN-M03  | Remove DOCTYPE declaration from output             | KILLED |
| REN-M04  | Remove CSS stylesheet from HTML head               | KILLED |
| REN-M05  | Remove entire `<head>` section                     | KILLED |
| REN-M06  | Remove `<body>` wrapper tags                       | KILLED |

### Coverage by behavior

- **Markdown rendering:** REN-M01, REN-M02 -- all killed. Tests verify table rendering and all markdown element conversion (headings, bold, italic, code, lists, blockquotes).
- **HTML document structure:** REN-M03, REN-M05, REN-M06 -- all killed. Tests verify DOCTYPE, `<head>`, and `<body>` presence.
- **CSS embedding:** REN-M04 -- killed. Tests verify `<style>` tag within `<head>`.

## Surviving Mutants

None. All 23 mutations were detected by the test suite.

## Assessment

**PASS** -- Kill rate 100.0% (threshold: >= 80%).

The test suite demonstrates strong fault-detection capability across all tested behaviors:

1. Every error path in `cli.py` is protected by tests that verify both the exit code and the stderr message content, including output channel correctness (stderr vs stdout).
2. The happy path in `cli.py` is protected by tests that verify all three return values, including path resolution, file name extraction, and UTF-8 content reading.
3. The renderer in `renderer.py` is protected by tests that verify every structural element of the HTML output (DOCTYPE, head, style, body) and every markdown element type (headings, inline markup, code blocks, lists, blockquotes, tables).

## Methodology

Since cosmic-ray encountered INTERNALERROR failures on Python 3.14 (mutations to the `if __name__` guard caused `SystemExit` during module import, crashing the test collector), a manual mutation testing approach was used:

1. **23 targeted mutations** were defined covering all decision points and data flow in the two target modules.
2. Each mutation was **applied in isolation** to the source file.
3. The relevant **test suite was executed** against the mutated code.
4. The source file was **restored** after each mutation.
5. A mutation was considered **killed** if any test failed, and **survived** if all tests passed.

Mutation categories applied:
- **Guard removal/negation:** Disabling or inverting conditional checks
- **Exit code changes:** Changing `sys.exit(1)` to `sys.exit(0)`
- **Output channel changes:** Redirecting stderr to stdout
- **Message suppression:** Removing print statements
- **Return value corruption:** Swapping, emptying, or altering return values
- **Logic inversion:** Changing `not in` to `in`, removing `not`
- **Data corruption:** Removing set members, changing encodings
- **Structure removal:** Deleting HTML document sections
- **Feature removal:** Removing plugin enablement, rendering steps

## Test Files Involved

- `/Users/andrealaforgia/dev/md-viewer/tests/test_cli.py` -- 14 tests covering CLI validation
- `/Users/andrealaforgia/dev/md-viewer/tests/test_integration.py` -- 6 tests covering end-to-end flow
- `/Users/andrealaforgia/dev/md-viewer/tests/test_renderer.py` -- 9 tests covering HTML rendering
