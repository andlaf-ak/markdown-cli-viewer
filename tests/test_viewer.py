"""Tests for Qt viewer window display (step 02-03).

Acceptance criteria:
- A window opens displaying the provided HTML content
- Window title matches the provided title string
- Window default size is approximately 900x700
- Closing the window causes the function to return

Test Budget: 3 behaviors x 2 = 6 max unit tests
  1. Window title is set correctly
  2. Window default size is approximately 900x700
  3. HTML content is loaded into QWebEngineView (uses QWebEngineView widget)
"""

import sys

import pytest

from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView


@pytest.fixture(scope="module")
def qapp():
    """Provide a QApplication instance for the test module."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app


class TestShowWindowAcceptance:
    """Acceptance: show_window creates a properly configured Qt window."""

    def test_creates_window_with_correct_title_and_size(self, qapp):
        """The viewer window has the expected title and approximate default size."""
        from md_viewer.viewer import create_viewer_window

        html = "<html><body><h1>Hello</h1></body></html>"
        title = "Test Document"
        base_url = ""

        window = create_viewer_window(html, title, base_url)

        assert window.windowTitle() == "Test Document"
        size = window.size()
        assert 850 <= size.width() <= 950, f"Width {size.width()} not near 900"
        assert 650 <= size.height() <= 750, f"Height {size.height()} not near 700"


class TestViewerWindowProperties:
    """Unit tests for viewer window configuration through create_viewer_window."""

    def test_window_title_matches_provided_title(self, qapp):
        """Window title is set to the provided title string."""
        from md_viewer.viewer import create_viewer_window

        window = create_viewer_window("<html></html>", "My Notes", "")

        assert window.windowTitle() == "My Notes"

    def test_window_default_size_is_900x700(self, qapp):
        """Window default size is 900 wide by 700 tall."""
        from md_viewer.viewer import create_viewer_window

        window = create_viewer_window("<html></html>", "Size Test", "")

        size = window.size()
        assert size.width() == 900
        assert size.height() == 700

    def test_window_contains_web_engine_view(self, qapp):
        """Window uses QWebEngineView as its central widget for rendering HTML."""
        from md_viewer.viewer import create_viewer_window

        window = create_viewer_window(
            "<html><body>Content</body></html>", "Web Test", ""
        )

        web_view = window.findChild(QWebEngineView)
        assert web_view is not None, "Window should contain a QWebEngineView"
