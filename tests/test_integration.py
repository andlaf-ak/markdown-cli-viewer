"""Integration tests for end-to-end validation order and happy path (step 03-05).

Acceptance criteria:
- Validation checks run in order: arg present, file exists, extension valid, file readable
- Happy path still works: valid .md file renders and displays
- Each error condition exits before the next check runs

Test Budget: 3 behaviors x 2 = 6 max unit tests
  1. Validation chain executes in the correct order (earlier check preempts later)
  2. Happy path: valid .md file flows through full pipeline to viewer
  3. Each error condition produces the correct stderr output and exit code
"""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from md_viewer.cli import parse_and_validate


@pytest.fixture
def valid_markdown_file(tmp_path):
    """Create a valid .md file with known content."""
    md = tmp_path / "readme.md"
    md.write_text("# Integration Test\n\nHello world.\n", encoding="utf-8")
    return md


class TestValidationOrderIntegration:
    """Integration: validation checks run in the documented order so that
    earlier failures preempt later checks."""

    @pytest.mark.parametrize(
        "argv,expected_stderr_fragment",
        [
            # Non-existent file with bad extension: existence check runs before
            # extension check, so we get "File not found", not "Not a Markdown file"
            (
                ["/no/such/file.txt"],
                "Error: File not found:",
            ),
            # No argument at all: arg-present check runs before everything else
            (
                [],
                "Usage: md-viewer <file.md>",
            ),
        ],
        ids=[
            "existence_checked_before_extension",
            "arg_present_checked_before_existence",
        ],
    )
    def test_earlier_validation_preempts_later_checks(
        self, capsys, argv, expected_stderr_fragment
    ):
        """Each validation check exits before the next check runs."""
        with pytest.raises(SystemExit) as exc_info:
            parse_and_validate(argv)

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert expected_stderr_fragment in captured.err

    def test_extension_checked_before_readability(self, tmp_path, capsys):
        """A file that exists but has a bad extension triggers the extension
        error, not the readability error -- even if the file is also unreadable."""
        bad_ext = tmp_path / "data.json"
        bad_ext.write_text("content", encoding="utf-8")
        os.chmod(bad_ext, 0o000)
        try:
            with pytest.raises(SystemExit) as exc_info:
                parse_and_validate([str(bad_ext)])

            assert exc_info.value.code == 1
            captured = capsys.readouterr()
            assert "Error: Not a Markdown file:" in captured.err
            assert "Cannot read file" not in captured.err
        finally:
            os.chmod(bad_ext, 0o644)


class TestHappyPathIntegration:
    """Integration: valid .md file flows through the full pipeline end-to-end."""

    def test_valid_markdown_file_renders_and_displays(self, valid_markdown_file):
        """A valid .md file passes all validation, gets rendered to HTML,
        and is handed to the viewer window (mocked to avoid GUI)."""
        from md_viewer.main import main

        with patch("md_viewer.main.show_window") as mock_show:
            main([str(valid_markdown_file)])

        mock_show.assert_called_once()
        html, title, base_url = mock_show.call_args[0]

        assert "<!DOCTYPE html>" in html
        assert "<h1>" in html
        assert "Integration Test" in html
        assert title == "readme.md - MD Viewer"
        assert base_url == Path(valid_markdown_file).parent.as_uri() + "/"


class TestEachErrorConditionIntegration:
    """Integration: each error condition produces the correct stderr and exit code."""

    @pytest.mark.parametrize(
        "description,argv_factory,expected_stderr_fragment",
        [
            (
                "no_argument",
                lambda _: [],
                "Usage: md-viewer <file.md>",
            ),
            (
                "file_not_found",
                lambda _: ["/nonexistent/path/file.md"],
                "Error: File not found: /nonexistent/path/file.md",
            ),
            (
                "invalid_extension",
                lambda tmp: [str(tmp / "exists.txt")],
                "Error: Not a Markdown file:",
            ),
            (
                "unreadable_file",
                lambda tmp: [str(tmp / "locked.md")],
                "Error: Cannot read file:",
            ),
        ],
        ids=["no_argument", "file_not_found", "invalid_extension", "unreadable_file"],
    )
    def test_error_condition_exits_with_code_1_and_correct_message(
        self, tmp_path, capsys, description, argv_factory, expected_stderr_fragment
    ):
        """Each validation failure exits with code 1 and the expected error on stderr."""
        # Set up files that need to exist on disk
        if description == "invalid_extension":
            f = tmp_path / "exists.txt"
            f.write_text("content", encoding="utf-8")
        elif description == "unreadable_file":
            f = tmp_path / "locked.md"
            f.write_text("# Secret\n", encoding="utf-8")
            os.chmod(f, 0o000)

        try:
            argv = argv_factory(tmp_path)
            with pytest.raises(SystemExit) as exc_info:
                parse_and_validate(argv)

            assert exc_info.value.code == 1
            captured = capsys.readouterr()
            assert expected_stderr_fragment in captured.err
            assert captured.out == ""
        finally:
            # Restore permissions if we changed them
            locked = tmp_path / "locked.md"
            if locked.exists():
                os.chmod(locked, 0o644)
