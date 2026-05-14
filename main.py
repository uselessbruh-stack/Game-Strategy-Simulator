"""
Game Strategy Simulator — PyQt5 Desktop Application

A professional game-theory toolkit for building, analyzing, and
visualizing strategic interactions.  Computes Nash Equilibria (pure
and mixed), renders payoff heatmaps, and exports results.

Usage:
    python main.py
"""

import sys
import os

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

from ui.main_window import MainWindow


def _load_stylesheet() -> str:
    """Read the dark-theme QSS from assets/styles/."""
    qss_path = os.path.join(
        os.path.dirname(__file__), "assets", "styles", "dark_theme.qss"
    )
    if os.path.isfile(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def main():
    # High-DPI support (call before QApplication)
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("Game Strategy Simulator")
    app.setOrganizationName("GameStrategySimulator")

    # Apply dark stylesheet
    stylesheet = _load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
