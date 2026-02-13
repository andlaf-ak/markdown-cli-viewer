"""Command-line interface for md-viewer."""

import argparse
import sys
from pathlib import Path


def parse_arguments(argv=None):
    """Parse and return CLI arguments for md-viewer."""
    parser = argparse.ArgumentParser(
        prog="md-viewer",
        description="A desktop Markdown viewer",
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Path to a Markdown file to view",
    )
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    return args


def parse_and_validate(argv):
    """Parse CLI arguments, resolve file path, and read file content.

    Returns:
        Tuple of (absolute_path, file_name, file_content).

    Raises:
        SystemExit: with code 1 if no file argument is provided,
            if the file does not exist, if the file extension
            is not a recognized Markdown extension, or if the
            file cannot be read.
    """
    args = parse_arguments(argv)
    if args.file is None:
        print("Usage: md-viewer <file.md>", file=sys.stderr)
        sys.exit(1)
    path = Path(args.file)
    if not path.exists():
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        sys.exit(1)
    valid_extensions = {".md", ".markdown", ".mdown", ".mkd"}
    if path.suffix.lower() not in valid_extensions:
        print(
            f"Error: Not a Markdown file: {args.file}"
            " (expected .md, .markdown, .mdown, or .mkd)",
            file=sys.stderr,
        )
        sys.exit(1)
    path = path.resolve()
    try:
        file_content = path.read_text(encoding="utf-8")
    except OSError:
        print(f"Error: Cannot read file: {args.file}", file=sys.stderr)
        sys.exit(1)
    return str(path), path.name, file_content


if __name__ == "__main__":
    parse_arguments()
