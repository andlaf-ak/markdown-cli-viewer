"""Command-line interface for md-viewer."""

import argparse
import sys


def main(argv=None):
    """Entry point for the md-viewer CLI."""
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


if __name__ == "__main__":
    main()
