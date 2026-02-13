"""Tests for CLI argument parsing, file reading, and validation.

Step 02-01 acceptance criteria:
- Given a valid .md file path, returns the absolute path, filename, and content
- Relative paths resolve correctly against the working directory
- Absolute paths are returned unchanged
- File content is read as UTF-8

Step 03-01 acceptance criteria:
- Running md-viewer with no arguments prints 'Usage: md-viewer <file.md>' to stderr
- Exit code is 1
- No window opens
- Usage message goes to stderr, not stdout

Step 03-02 acceptance criteria:
- Non-existent file produces 'Error: File not found: <path>' on stderr
- Exit code is 1
- No window opens
- Both relative and absolute paths appear correctly in the error message

Test Budget: 5 behaviors x 2 = 10 max unit tests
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


class TestNoArgumentUsageMessage:
    """Acceptance + unit tests for step 03-01: no-argument usage message."""

    def test_no_arguments_prints_usage_to_stderr_and_exits_with_code_1(self, capsys):
        """Acceptance test: no arguments -> usage on stderr, exit code 1."""
        with pytest.raises(SystemExit) as exc_info:
            parse_and_validate([])

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert captured.err == "Usage: md-viewer <file.md>\n"

    def test_no_arguments_produces_no_stdout(self, capsys):
        """Unit test: usage message goes only to stderr, stdout stays empty."""
        with pytest.raises(SystemExit):
            parse_and_validate([])

        captured = capsys.readouterr()
        assert captured.out == ""


class TestFileNotFoundError:
    """Acceptance + unit tests for step 03-02: file-not-found error message."""

    def test_nonexistent_file_prints_error_to_stderr_and_exits_with_code_1(
        self, capsys
    ):
        """Acceptance test: non-existent file -> error on stderr, exit code 1."""
        with pytest.raises(SystemExit) as exc_info:
            parse_and_validate(["/no/such/file.md"])

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert captured.err == "Error: File not found: /no/such/file.md\n"
        assert captured.out == ""

    @pytest.mark.parametrize(
        "file_arg,expected_path_in_message",
        [
            ("relative/missing.md", "relative/missing.md"),
            ("/absolute/missing.md", "/absolute/missing.md"),
        ],
        ids=["relative_path", "absolute_path"],
    )
    def test_error_message_preserves_user_provided_path_form(
        self, capsys, file_arg, expected_path_in_message
    ):
        """Unit test: error message shows path exactly as user typed it."""
        with pytest.raises(SystemExit) as exc_info:
            parse_and_validate([file_arg])

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert (
            captured.err
            == f"Error: File not found: {expected_path_in_message}\n"
        )
