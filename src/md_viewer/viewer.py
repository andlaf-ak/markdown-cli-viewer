"""Viewer window for md-viewer."""

import sys

from PySide6.QtCore import QSize, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QMainWindow


def create_viewer_window(html: str, title: str, base_url: str) -> QMainWindow:
    """Create and configure the viewer window without starting the event loop.

    Returns the QMainWindow so callers (and tests) can inspect it.
    """
    window = QMainWindow()
    window.setWindowTitle(title)
    window.resize(QSize(900, 700))

    web_view = QWebEngineView(window)
    web_view.setHtml(html, QUrl(base_url) if base_url else QUrl())
    window.setCentralWidget(web_view)

    return window


def show_window(html: str, title: str, base_url: str) -> None:
    """Open a Qt window displaying the given HTML content.

    Creates a QApplication (if needed), builds the viewer window,
    shows it, and runs the event loop until the window is closed.
    """
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    window = create_viewer_window(html, title, base_url)
    window.show()
    app.exec()
