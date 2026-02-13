"""Tests for Markdown-to-HTML rendering with CSS styling (step 02-02).

Acceptance criteria:
- Headings h1 through h6 produce distinct HTML heading tags
- Bold, italic, and inline code produce correct HTML markup
- Fenced code blocks produce pre/code HTML blocks
- Ordered and unordered lists produce ol/ul HTML elements
- Blockquotes produce blockquote HTML elements
- Tables produce table/thead/tbody HTML structure
- Output is a complete HTML document with DOCTYPE, head, and body
- CSS stylesheet is embedded in a style tag in the head

Test Budget: 8 behaviors x 2 = 16 max unit tests
"""

import pytest

from md_viewer.renderer import render_markdown


FULL_MARKDOWN = """\
# Heading 1

## Heading 2

**bold** *italic* `code`

```python
print("hello")
```

- apple
- banana

1. first
2. second

> a blockquote

| Name | Age |
|------|-----|
| Alice | 30 |
"""


class TestRenderMarkdownAcceptance:
    """Acceptance test: render_markdown converts markdown to a complete styled HTML document."""

    def test_renders_complete_html_document_with_all_elements(self):
        html = render_markdown(FULL_MARKDOWN)

        # Complete HTML document structure
        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "<head>" in html
        assert "<body>" in html
        assert "</html>" in html

        # CSS embedded in style tag
        assert "<style>" in html
        assert "</style>" in html

        # Headings
        assert "<h1>" in html
        assert "<h2>" in html

        # Inline formatting
        assert "<strong>" in html
        assert "<em>" in html
        assert "<code>" in html

        # Code block
        assert "<pre>" in html

        # Lists
        assert "<ul>" in html
        assert "<ol>" in html
        assert "<li>" in html

        # Blockquote
        assert "<blockquote>" in html

        # Table
        assert "<table>" in html
        assert "<thead>" in html
        assert "<tbody>" in html


class TestRenderMarkdownElements:
    """Unit tests for individual markdown element rendering through render_markdown."""

    @pytest.mark.parametrize(
        "level",
        [1, 2, 3, 4, 5, 6],
        ids=[f"h{i}" for i in range(1, 7)],
    )
    def test_heading_produces_correct_tag(self, level):
        markdown = f"{'#' * level} Heading {level}"
        html = render_markdown(markdown)
        assert f"<h{level}>Heading {level}</h{level}>" in html

    @pytest.mark.parametrize(
        "markdown_input,expected_tag",
        [
            ("**bold text**", "<strong>bold text</strong>"),
            ("*italic text*", "<em>italic text</em>"),
            ("`inline code`", "<code>inline code</code>"),
        ],
        ids=["bold", "italic", "inline_code"],
    )
    def test_inline_markup_produces_correct_html(self, markdown_input, expected_tag):
        html = render_markdown(markdown_input)
        assert expected_tag in html

    def test_fenced_code_block_produces_pre_code(self):
        markdown = "```python\nx = 1\n```"
        html = render_markdown(markdown)
        assert "<pre>" in html
        assert '<code class="language-python">' in html
        assert "x = 1" in html

    @pytest.mark.parametrize(
        "markdown_input,expected_list_tag",
        [
            ("- apple\n- banana", "<ul>"),
            ("1. first\n2. second", "<ol>"),
        ],
        ids=["unordered", "ordered"],
    )
    def test_list_produces_correct_html(self, markdown_input, expected_list_tag):
        html = render_markdown(markdown_input)
        assert expected_list_tag in html
        assert "<li>" in html

    def test_blockquote_produces_blockquote_tag(self):
        html = render_markdown("> quoted text")
        assert "<blockquote>" in html
        assert "quoted text" in html

    def test_table_produces_thead_and_tbody(self):
        markdown = "| Name | Age |\n|------|-----|\n| Alice | 30 |"
        html = render_markdown(markdown)
        assert "<table>" in html
        assert "<thead>" in html
        assert "<tbody>" in html
        assert "<th>" in html
        assert "<td>" in html


class TestRenderMarkdownDocumentStructure:
    """Unit tests for HTML document structure and CSS embedding."""

    def test_output_is_complete_html_document(self):
        html = render_markdown("# Hello")
        assert html.startswith("<!DOCTYPE html>")
        assert "<html" in html
        assert "<head>" in html
        assert "<body>" in html
        assert "</body>" in html
        assert "</html>" in html

    def test_css_stylesheet_is_embedded_in_head(self):
        html = render_markdown("# Hello")
        head_start = html.index("<head>")
        head_end = html.index("</head>")
        head_content = html[head_start:head_end]
        assert "<style>" in head_content
        assert "</style>" in head_content


class TestStylesheetContent:
    """Unit tests verifying the embedded CSS covers required element styling."""

    def test_stylesheet_covers_required_elements(self):
        html = render_markdown("# Hello")
        style_start = html.index("<style>") + len("<style>")
        style_end = html.index("</style>")
        css = html[style_start:style_end]

        assert "body" in css
        assert "font" in css.lower()
        assert "pre" in css or "code" in css
        assert "table" in css
        assert "blockquote" in css
        assert "hr" in css or "border" in css
