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

Step 03-03 acceptance criteria:
- Files without .md/.markdown/.mdown/.mkd extension produce a clear error on stderr
- Error message names the file and lists accepted extensions
- Exit code is 1
- Extension matching is case-insensitive (.MD, .Md are accepted)
- No window opens for rejected files

Step 03-04 acceptance criteria:
- Unreadable files produce 'Error: Cannot read file: <path>' on stderr
- Exit code is 1
- No window opens
- Error is raised before any GUI initialization

Test Budget: 10 behaviors x 2 = 20 max unit tests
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


class TestInvalidFileExtension:
    """Acceptance + unit tests for step 03-03: invalid file extension rejection."""

    def test_non_markdown_file_prints_error_to_stderr_and_exits_with_code_1(
        self, tmp_path, capsys
    ):
        """Acceptance test: non-markdown extension -> error on stderr, exit code 1."""
        txt_file = tmp_path / "readme.txt"
        txt_file.write_text("some content", encoding="utf-8")

        with pytest.raises(SystemExit) as exc_info:
            parse_and_validate([str(txt_file)])

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert captured.err == (
            f"Error: Not a Markdown file: {txt_file}"
            " (expected .md, .markdown, .mdown, or .mkd)\n"
        )
        assert captured.out == ""

    @pytest.mark.parametrize(
        "filename",
        ["data.json", "notes.txt", "report.pdf", "image.png", "script.py"],
        ids=["json", "txt", "pdf", "png", "py"],
    )
    def test_rejects_non_markdown_extensions(self, tmp_path, capsys, filename):
        """Unit test: various non-markdown extensions are rejected."""
        bad_file = tmp_path / filename
        bad_file.write_text("content", encoding="utf-8")

        with pytest.raises(SystemExit) as exc_info:
            parse_and_validate([str(bad_file)])

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "Error: Not a Markdown file:" in captured.err
        assert str(bad_file) in captured.err

    @pytest.mark.parametrize(
        "filename",
        [
            "readme.md",
            "readme.markdown",
            "readme.mdown",
            "readme.mkd",
            "README.MD",
            "notes.Markdown",
            "file.MDOWN",
            "doc.Mkd",
        ],
        ids=["md", "markdown", "mdown", "mkd", "MD_upper", "Markdown_mixed", "MDOWN_upper", "Mkd_mixed"],
    )
    def test_accepts_valid_markdown_extensions_case_insensitive(
        self, tmp_path, filename
    ):
        """Unit test: all valid markdown extensions accepted, case-insensitive."""
        md_file = tmp_path / filename
        md_file.write_text("# Title\n", encoding="utf-8")

        file_path, file_name, file_content = parse_and_validate([str(md_file)])

        assert file_path == str(md_file.resolve())
        assert file_name == filename
        assert file_content == "# Title\n"


class TestUnreadableFileError:
    """Acceptance + unit tests for step 03-04: unreadable file error message."""

    def test_unreadable_file_prints_error_to_stderr_and_exits_with_code_1(
        self, tmp_path, capsys
    ):
        """Acceptance test: unreadable file -> error on stderr, exit code 1."""
        md_file = tmp_path / "locked.md"
        md_file.write_text("# Secret\n", encoding="utf-8")
        os.chmod(md_file, 0o000)
        try:
            with pytest.raises(SystemExit) as exc_info:
                parse_and_validate([str(md_file)])

            assert exc_info.value.code == 1
            captured = capsys.readouterr()
            assert captured.err == f"Error: Cannot read file: {md_file}\n"
            assert captured.out == ""
        finally:
            os.chmod(md_file, 0o644)

    def test_unreadable_file_uses_original_path_in_error_message(
        self, tmp_path, capsys
    ):
        """Unit test: error message shows the path as the user provided it."""
        md_file = tmp_path / "private.md"
        md_file.write_text("# Private\n", encoding="utf-8")
        os.chmod(md_file, 0o000)
        try:
            with pytest.raises(SystemExit) as exc_info:
                parse_and_validate([str(md_file)])

            assert exc_info.value.code == 1
            captured = capsys.readouterr()
            assert "Cannot read file:" in captured.err
            assert str(md_file) in captured.err
        finally:
            os.chmod(md_file, 0o644)
