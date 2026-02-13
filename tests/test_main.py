"""Tests for main pipeline integration wiring (step 02-04).

Acceptance criteria:
- Running md-viewer with a valid .md file opens a window with rendered content
- The window title includes the filename (format: "<filename> - MD Viewer")
- Closing the window exits the process with code 0
- The full pipeline completes within 2 seconds on a modern machine

Test Budget: 2 behaviors x 2 = 4 max unit tests
  1. Pipeline wires parse_and_validate -> render_markdown -> show_window with correct args
  2. Process exits with code 0 after pipeline completes
"""

from pathlib import Path
from unittest.mock import patch

import pytest


@pytest.fixture
def markdown_file(tmp_path):
    """Create a temporary markdown file with known content."""
    md = tmp_path / "notes.md"
    md.write_text("# Hello World\n", encoding="utf-8")
    return md


class TestMainPipelineAcceptance:
    """Acceptance: main() wires the full pipeline from CLI args to viewer window."""

    def test_main_opens_viewer_with_rendered_markdown_and_correct_title(
        self, markdown_file
    ):
        """main() parses the file, renders markdown, and opens the viewer
        with the correct HTML, title, and base URL."""
        from md_viewer.main import main

        with patch("md_viewer.main.show_window") as mock_show:
            main([str(markdown_file)])

        mock_show.assert_called_once()
        args = mock_show.call_args
        html, title, base_url = args[0][0], args[0][1], args[0][2]

        # HTML contains rendered content
        assert "<h1>" in html
        assert "Hello World" in html
        assert "<!DOCTYPE html>" in html

        # Title follows format: "<filename> - MD Viewer"
        assert title == "notes.md - MD Viewer"

        # Base URL points to the file's parent directory
        expected_base = Path(markdown_file).parent.as_uri() + "/"
        assert base_url == expected_base


class TestMainPipelineWiring:
    """Unit tests for main() pipeline wiring through the driving port."""

    def test_main_constructs_base_url_from_file_parent_directory(self, tmp_path):
        """main() derives the base_url from the parent directory of the input file."""
        subdir = tmp_path / "docs"
        subdir.mkdir()
        md = subdir / "readme.md"
        md.write_text("text\n", encoding="utf-8")

        from md_viewer.main import main

        with patch("md_viewer.main.show_window") as mock_show:
            main([str(md)])

        _, _, base_url = mock_show.call_args[0]
        assert base_url == subdir.as_uri() + "/"

    def test_main_returns_cleanly_after_pipeline_completes(self, markdown_file):
        """main() returns without raising after the full pipeline executes."""
        from md_viewer.main import main

        with patch("md_viewer.main.show_window"):
            result = main([str(markdown_file)])

        assert result is None
