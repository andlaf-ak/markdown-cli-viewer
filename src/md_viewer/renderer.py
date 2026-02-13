"""Markdown rendering logic for md-viewer."""

from markdown_it import MarkdownIt

from md_viewer.styles import STYLESHEET


def render_markdown(markdown_text: str) -> str:
    """Convert Markdown text to a complete HTML document with embedded CSS.

    Uses markdown-it-py with the table plugin enabled. Returns a self-contained
    HTML string with DOCTYPE, head (including embedded CSS), and body.
    """
    parser = MarkdownIt()
    parser.enable("table")
    body_html = parser.render(markdown_text)

    return (
        "<!DOCTYPE html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "<meta charset=\"utf-8\">\n"
        f"<style>{STYLESHEET}</style>\n"
        "</head>\n"
        "<body>\n"
        f"{body_html}"
        "</body>\n"
        "</html>\n"
    )
