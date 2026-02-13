"""Tests for CLI argument parsing and file reading (step 02-01).

Acceptance criteria:
- Given a valid .md file path, returns the absolute path, filename, and content
- Relative paths resolve correctly against the working directory
- Absolute paths are returned unchanged
- File content is read as UTF-8

Test Budget: 2 behaviors x 2 = 4 max unit tests
"""

import os

import pytest

from md_viewer.cli import parse_and_validate


@pytest.fixture
def markdown_file(tmp_path):
    """Create a temporary markdown file with known UTF-8 content."""
    md = tmp_path / "example.md"
    md.write_text("# Hello\n\nThis is **markdown**.\n", encoding="utf-8")
    return md


class TestParseAndValidateAcceptance:
    """Acceptance test: parse_and_validate returns correct tuple for a valid file."""

    def test_returns_absolute_path_filename_and_content_for_valid_file(
        self, markdown_file
    ):
        argv = [str(markdown_file)]

        file_path, file_name, file_content = parse_and_validate(argv)

        assert file_path == str(markdown_file.resolve())
        assert file_name == "example.md"
        assert file_content == "# Hello\n\nThis is **markdown**.\n"


class TestParseAndValidatePathResolution:
    """Unit tests for path resolution and file reading through parse_and_validate."""

    @pytest.mark.parametrize(
        "use_relative_path",
        [True, False],
        ids=["relative_path", "absolute_path"],
    )
    def test_resolves_path_to_absolute(self, tmp_path, use_relative_path):
        md = tmp_path / "notes.md"
        md.write_text("content", encoding="utf-8")

        if use_relative_path:
            original_cwd = os.getcwd()
            os.chdir(tmp_path)
            try:
                argv = ["notes.md"]
                file_path, file_name, _ = parse_and_validate(argv)
            finally:
                os.chdir(original_cwd)
        else:
            argv = [str(md)]
            file_path, file_name, _ = parse_and_validate(argv)

        assert file_path == str(md.resolve())
        assert file_name == "notes.md"

    def test_reads_file_content_as_utf8(self, tmp_path):
        md = tmp_path / "unicode.md"
        md.write_text("Sch\u00f6ne Gr\u00fc\u00dfe\n", encoding="utf-8")

        argv = [str(md)]

        _, _, file_content = parse_and_validate(argv)

        assert file_content == "Sch\u00f6ne Gr\u00fc\u00dfe\n"
