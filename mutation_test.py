#!/usr/bin/env python3
"""Manual mutation testing for md-viewer.

Applies targeted mutations to cli.py and renderer.py,
runs the test suite against each mutation, and reports
which mutations were killed vs survived.
"""

import subprocess
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
SRC_DIR = PROJECT_ROOT / "src" / "md_viewer"
PYTEST = str(PROJECT_ROOT / ".venv-mutation" / "bin" / "pytest")

CLI_PY = SRC_DIR / "cli.py"
RENDERER_PY = SRC_DIR / "renderer.py"

CLI_TESTS = "tests/test_cli.py tests/test_integration.py"
RENDERER_TESTS = "tests/test_renderer.py tests/test_integration.py"


def read_file(path):
    return path.read_text(encoding="utf-8")


def write_file(path, content):
    path.write_text(content, encoding="utf-8")


def run_tests(test_files):
    """Run pytest. Returns True if tests PASS, False if they FAIL."""
    cmd = f"{PYTEST} {test_files} -x -q --tb=no --no-header"
    result = subprocess.run(
        cmd, shell=True, capture_output=True, text=True,
        cwd=str(PROJECT_ROOT), timeout=60
    )
    return result.returncode == 0


def apply_mutation(file_path, original, mutated_content):
    """Apply a mutation and return the original content for restoration."""
    write_file(file_path, mutated_content)


def restore(file_path, original_content):
    """Restore original file content."""
    write_file(file_path, original_content)


# ============================================================
# MUTATION DEFINITIONS
# Each mutation: (id, file, description, old_fragment, new_fragment)
# ============================================================

CLI_MUTATIONS = [
    # --- M1: Remove no-argument check ---
    (
        "CLI-M01",
        "Remove no-argument check (args.file is None -> False)",
        "    if args.file is None:\n"
        "        print(\"Usage: md-viewer <file.md>\", file=sys.stderr)\n"
        "        sys.exit(1)",
        "    if False:\n"
        "        print(\"Usage: md-viewer <file.md>\", file=sys.stderr)\n"
        "        sys.exit(1)",
    ),
    # --- M2: Negate existence check ---
    (
        "CLI-M02",
        "Negate file existence check (not path.exists() -> path.exists())",
        "    if not path.exists():",
        "    if path.exists():",
    ),
    # --- M3: Change exit code for missing argument ---
    (
        "CLI-M03",
        "Change exit code for missing argument (1 -> 0)",
        "    if args.file is None:\n"
        "        print(\"Usage: md-viewer <file.md>\", file=sys.stderr)\n"
        "        sys.exit(1)",
        "    if args.file is None:\n"
        "        print(\"Usage: md-viewer <file.md>\", file=sys.stderr)\n"
        "        sys.exit(0)",
    ),
    # --- M4: Change exit code for file not found ---
    (
        "CLI-M04",
        "Change exit code for file-not-found (1 -> 0)",
        "    if not path.exists():\n"
        "        print(f\"Error: File not found: {args.file}\", file=sys.stderr)\n"
        "        sys.exit(1)",
        "    if not path.exists():\n"
        "        print(f\"Error: File not found: {args.file}\", file=sys.stderr)\n"
        "        sys.exit(0)",
    ),
    # --- M5: Remove extension validation entirely ---
    (
        "CLI-M05",
        "Remove extension validation (condition -> False)",
        "    if path.suffix.lower() not in valid_extensions:",
        "    if False:",
    ),
    # --- M6: Change valid extensions set (remove .md) ---
    (
        "CLI-M06",
        "Remove .md from valid extensions set",
        '    valid_extensions = {".md", ".markdown", ".mdown", ".mkd"}',
        '    valid_extensions = {".markdown", ".mdown", ".mkd"}',
    ),
    # --- M7: Remove case-insensitive comparison ---
    (
        "CLI-M07",
        "Remove .lower() from extension check (case-sensitive)",
        "    if path.suffix.lower() not in valid_extensions:",
        "    if path.suffix not in valid_extensions:",
    ),
    # --- M8: Change exit code for bad extension ---
    (
        "CLI-M08",
        "Change exit code for invalid extension (1 -> 0)",
        "        print(\n"
        "            f\"Error: Not a Markdown file: {args.file}\"\n"
        "            \" (expected .md, .markdown, .mdown, or .mkd)\",\n"
        "            file=sys.stderr,\n"
        "        )\n"
        "        sys.exit(1)",
        "        print(\n"
        "            f\"Error: Not a Markdown file: {args.file}\"\n"
        "            \" (expected .md, .markdown, .mdown, or .mkd)\",\n"
        "            file=sys.stderr,\n"
        "        )\n"
        "        sys.exit(0)",
    ),
    # --- M9: Remove error message for file not found (empty stderr) ---
    (
        "CLI-M09",
        "Remove error message for file-not-found (suppress print)",
        "    if not path.exists():\n"
        "        print(f\"Error: File not found: {args.file}\", file=sys.stderr)\n"
        "        sys.exit(1)",
        "    if not path.exists():\n"
        "        sys.exit(1)",
    ),
    # --- M10: Redirect usage message to stdout instead of stderr ---
    (
        "CLI-M10",
        "Redirect usage message to stdout instead of stderr",
        "        print(\"Usage: md-viewer <file.md>\", file=sys.stderr)",
        "        print(\"Usage: md-viewer <file.md>\")",
    ),
    # --- M11: Remove OSError catch (let exception propagate) ---
    (
        "CLI-M11",
        "Remove OSError handling (remove try/except block)",
        "    try:\n"
        "        file_content = path.read_text(encoding=\"utf-8\")\n"
        "    except OSError:\n"
        "        print(f\"Error: Cannot read file: {args.file}\", file=sys.stderr)\n"
        "        sys.exit(1)",
        "    file_content = path.read_text(encoding=\"utf-8\")",
    ),
    # --- M12: Change return tuple order ---
    (
        "CLI-M12",
        "Swap return values: file name and path reversed",
        "    return str(path), path.name, file_content",
        "    return path.name, str(path), file_content",
    ),
    # --- M13: Return empty string instead of file content ---
    (
        "CLI-M13",
        "Return empty string instead of file content",
        "    return str(path), path.name, file_content",
        '    return str(path), path.name, ""',
    ),
    # --- M14: Remove path.resolve() call ---
    (
        "CLI-M14",
        "Remove path.resolve() -- return non-absolute path",
        "    path = path.resolve()\n"
        "    try:",
        "    try:",
    ),
    # --- M15: Change encoding from utf-8 to ascii ---
    (
        "CLI-M15",
        "Change file encoding from utf-8 to ascii",
        '        file_content = path.read_text(encoding="utf-8")',
        '        file_content = path.read_text(encoding="ascii")',
    ),
    # --- M16: Negate extension check logic (not in -> in) ---
    (
        "CLI-M16",
        "Invert extension check (not in -> in): accepts only bad extensions",
        "    if path.suffix.lower() not in valid_extensions:",
        "    if path.suffix.lower() in valid_extensions:",
    ),
    # --- M17: Change exit code for unreadable file ---
    (
        "CLI-M17",
        "Change exit code for unreadable file (1 -> 0)",
        "    except OSError:\n"
        "        print(f\"Error: Cannot read file: {args.file}\", file=sys.stderr)\n"
        "        sys.exit(1)",
        "    except OSError:\n"
        "        print(f\"Error: Cannot read file: {args.file}\", file=sys.stderr)\n"
        "        sys.exit(0)",
    ),
]

RENDERER_MUTATIONS = [
    # --- R1: Remove table plugin enable ---
    (
        "REN-M01",
        "Remove table plugin (parser.enable('table') deleted)",
        '    parser.enable("table")\n'
        "    body_html = parser.render(markdown_text)",
        "    body_html = parser.render(markdown_text)",
    ),
    # --- R2: Return empty HTML document ---
    (
        "REN-M02",
        "Return empty body (skip markdown rendering)",
        "    body_html = parser.render(markdown_text)\n"
        "\n"
        "    return (\n"
        "        \"<!DOCTYPE html>\\n\"\n"
        "        \"<html lang=\\\"en\\\">\\n\"\n"
        "        \"<head>\\n\"\n"
        "        \"<meta charset=\\\"utf-8\\\">\\n\"\n"
        "        f\"<style>{STYLESHEET}</style>\\n\"\n"
        "        \"</head>\\n\"\n"
        "        \"<body>\\n\"\n"
        "        f\"{body_html}\"\n"
        "        \"</body>\\n\"\n"
        "        \"</html>\\n\"\n"
        "    )",
        "    body_html = parser.render(markdown_text)\n"
        "\n"
        "    return (\n"
        "        \"<!DOCTYPE html>\\n\"\n"
        "        \"<html lang=\\\"en\\\">\\n\"\n"
        "        \"<head>\\n\"\n"
        "        \"<meta charset=\\\"utf-8\\\">\\n\"\n"
        "        f\"<style>{STYLESHEET}</style>\\n\"\n"
        "        \"</head>\\n\"\n"
        "        \"<body>\\n\"\n"
        "        \"</body>\\n\"\n"
        "        \"</html>\\n\"\n"
        "    )",
    ),
    # --- R3: Remove DOCTYPE declaration ---
    (
        "REN-M03",
        "Remove DOCTYPE declaration from output",
        "        \"<!DOCTYPE html>\\n\"",
        "        \"\\n\"",
    ),
    # --- R4: Remove stylesheet embedding ---
    (
        "REN-M04",
        "Remove CSS stylesheet from HTML head",
        "        f\"<style>{STYLESHEET}</style>\\n\"",
        "        \"\\n\"",
    ),
    # --- R5: Remove <head> section entirely ---
    (
        "REN-M05",
        "Remove entire <head> section",
        "        \"<head>\\n\"\n"
        "        \"<meta charset=\\\"utf-8\\\">\\n\"\n"
        "        f\"<style>{STYLESHEET}</style>\\n\"\n"
        "        \"</head>\\n\"",
        "        \"\"",
    ),
    # --- R6: Remove <body> tags ---
    (
        "REN-M06",
        "Remove <body> wrapper tags",
        "        \"<body>\\n\"\n"
        "        f\"{body_html}\"\n"
        "        \"</body>\\n\"",
        "        f\"{body_html}\"",
    ),
]


def run_mutation_suite(file_path, mutations, test_files, module_name):
    """Run all mutations for a given module and return results."""
    original_content = read_file(file_path)
    results = []

    for mut_id, description, old_frag, new_frag in mutations:
        # Apply mutation
        mutated = original_content.replace(old_frag, new_frag, 1)
        if mutated == original_content:
            print(f"  WARNING: {mut_id} - fragment not found, skipping")
            results.append((mut_id, description, "SKIPPED", "Fragment not found in source"))
            continue

        apply_mutation(file_path, original_content, mutated)

        try:
            tests_pass = run_tests(test_files)
            if tests_pass:
                status = "SURVIVED"
                detail = "Tests passed with mutation -- mutation NOT detected"
            else:
                status = "KILLED"
                detail = "Tests failed -- mutation detected"
        except subprocess.TimeoutExpired:
            status = "KILLED"
            detail = "Test timed out -- mutation detected (infinite loop or hang)"
        except Exception as e:
            status = "ERROR"
            detail = str(e)
        finally:
            restore(file_path, original_content)

        results.append((mut_id, description, status, detail))
        icon = "KILLED" if status == "KILLED" else ("SURVIVED <<<" if status == "SURVIVED" else status)
        print(f"  {mut_id}: {icon} - {description}")

    return results


def main():
    print("=" * 70)
    print("MUTATION TESTING REPORT - md-viewer")
    print("=" * 70)

    # Verify baseline tests pass first
    print("\n[Baseline] Running tests to confirm green bar...")
    cli_pass = run_tests(CLI_TESTS)
    ren_pass = run_tests(RENDERER_TESTS)
    if not cli_pass or not ren_pass:
        print("FATAL: Baseline tests do not pass. Aborting mutation testing.")
        sys.exit(1)
    print("[Baseline] All tests pass. Proceeding with mutations.\n")

    # --- CLI mutations ---
    print(f"--- cli.py mutations ({len(CLI_MUTATIONS)} total) ---")
    cli_results = run_mutation_suite(CLI_PY, CLI_MUTATIONS, CLI_TESTS, "cli.py")

    print()

    # --- Renderer mutations ---
    print(f"--- renderer.py mutations ({len(RENDERER_MUTATIONS)} total) ---")
    ren_results = run_mutation_suite(RENDERER_PY, RENDERER_MUTATIONS, RENDERER_TESTS, "renderer.py")

    # --- Summary ---
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    for name, results in [("cli.py", cli_results), ("renderer.py", ren_results)]:
        applicable = [(r) for r in results if r[2] != "SKIPPED"]
        killed = [r for r in applicable if r[2] == "KILLED"]
        survived = [r for r in applicable if r[2] == "SURVIVED"]
        errors = [r for r in applicable if r[2] == "ERROR"]
        total = len(applicable)
        kill_count = len(killed)
        rate = (kill_count / total * 100) if total > 0 else 0

        print(f"\n  {name}:")
        print(f"    Total mutations: {total}")
        print(f"    Killed:   {kill_count}")
        print(f"    Survived: {len(survived)}")
        print(f"    Errors:   {len(errors)}")
        print(f"    Kill rate: {rate:.1f}%")

        if survived:
            print(f"    Surviving mutants:")
            for mut_id, desc, status, detail in survived:
                print(f"      - {mut_id}: {desc}")

    # Overall
    all_results = cli_results + ren_results
    all_applicable = [r for r in all_results if r[2] != "SKIPPED"]
    all_killed = [r for r in all_applicable if r[2] == "KILLED"]
    all_survived = [r for r in all_applicable if r[2] == "SURVIVED"]
    overall_total = len(all_applicable)
    overall_killed = len(all_killed)
    overall_rate = (overall_killed / overall_total * 100) if overall_total > 0 else 0

    print(f"\n  OVERALL:")
    print(f"    Total mutations: {overall_total}")
    print(f"    Killed:   {overall_killed}")
    print(f"    Survived: {len(all_survived)}")
    print(f"    Kill rate: {overall_rate:.1f}%")

    if overall_rate >= 80:
        assessment = "PASS"
    elif overall_rate >= 70:
        assessment = "WARN"
    else:
        assessment = "FAIL"
    print(f"\n  Assessment: {assessment} (threshold >= 80%)")

    # Return data for report generation
    return {
        "cli": cli_results,
        "renderer": ren_results,
        "overall_rate": overall_rate,
        "assessment": assessment,
    }


if __name__ == "__main__":
    main()
