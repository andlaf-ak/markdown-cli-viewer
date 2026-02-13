"""Smoke tests for md-viewer project scaffold.

Validates that the project is correctly packaged, installable,
and exposes the expected entry point.
"""

import importlib
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


class TestProjectScaffold:
    """Acceptance tests for step 01-01: project scaffold and packaging."""

    def test_md_viewer_package_is_importable(self):
        """The md_viewer package can be imported without errors."""
        mod = importlib.import_module("md_viewer")
        assert mod is not None

    def test_stub_modules_are_importable(self):
        """All stub modules within md_viewer are importable."""
        module_names = [
            "md_viewer.main",
            "md_viewer.cli",
            "md_viewer.renderer",
            "md_viewer.viewer",
            "md_viewer.styles",
        ]
        for name in module_names:
            mod = importlib.import_module(name)
            assert mod is not None, f"Failed to import {name}"

    def test_cli_entry_point_is_callable(self):
        """The md-viewer CLI entry point is registered and exits cleanly."""
        result = subprocess.run(
            [sys.executable, "-m", "md_viewer.cli", "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        # Entry point should not crash; exit code 0 for --help
        assert result.returncode == 0, (
            f"CLI exited with {result.returncode}: {result.stderr}"
        )

    def test_tests_directory_has_init(self):
        """The tests/ directory contains an __init__.py file."""
        init_file = PROJECT_ROOT / "tests" / "__init__.py"
        assert init_file.exists(), "tests/__init__.py does not exist"
