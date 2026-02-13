"""Application entry point for md-viewer."""

import sys
from pathlib import Path

from md_viewer.cli import parse_and_validate
from md_viewer.renderer import render_markdown
from md_viewer.viewer import show_window


def main(argv=None):
    """Run the md-viewer pipeline: parse CLI args, render markdown, show window."""
    if argv is None:
        argv = sys.argv[1:]

    file_path, file_name, content = parse_and_validate(argv)
    html = render_markdown(content)
    title = f"{file_name} - MD Viewer"
    base_url = Path(file_path).parent.as_uri() + "/"
    show_window(html, title, base_url)


if __name__ == "__main__":
    main()
    sys.exit(0)
