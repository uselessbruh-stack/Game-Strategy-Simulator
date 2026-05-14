"""
main_window.py – Application main window with menus, toolbar, status bar,
and central splitter layout hosting the editor, visualization, and results.
"""

from __future__ import annotations

import os
from typing import Optional

from PyQt5.QtCore import QSettings, QSize, Qt
from PyQt5.QtGui import QIcon, QKeySequence
from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QFileDialog,
    QFrame,
    QMainWindow,
    QMessageBox,
    QScrollArea,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from core.game_calculator import analyze_game, compute_nash_equilibria
from core.game_models import Game
from ui.game_editor import GameEditor
from ui.results_panel import ResultsPanel
from ui.visualization import VisualizationPanel
from utils.export import export_to_csv, export_to_png, export_to_pdf


_SETTINGS_ORG = "GameStrategySimulator"
_SETTINGS_APP = "GSS"
_RECENT_GAMES_KEY = "recentGames"
_MAX_RECENT = 8
_GAME_FILTER = "Game Files (*.game);;All Files (*)"


class MainWindow(QMainWindow):
    """Top-level application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game Strategy Simulator")
        self.setMinimumSize(1100, 700)
        self.resize(1300, 800)

        self._current_path: Optional[str] = None
        self._unsaved = False

        self._settings = QSettings(_SETTINGS_ORG, _SETTINGS_APP)
        self._recent: list[str] = self._settings.value(_RECENT_GAMES_KEY, [], type=list)

        self._build_central()
        self._build_menu_bar()
        self._build_toolbar()
        self._build_status_bar()
        self._connect_signals()

    # ==================================================================
    # Central widget
    # ==================================================================

    def _build_central(self):
        # Left: scrollable column containing editor + results
        self.editor = GameEditor()
        self.results = ResultsPanel()

        left_content = QWidget()
        left_layout = QVBoxLayout(left_content)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(0)
        left_layout.addWidget(self.editor)
        left_layout.addWidget(self.results)
        left_layout.addStretch()

        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFrameShape(QFrame.NoFrame)
        left_scroll.setWidget(left_content)
        left_scroll.setMinimumWidth(420)
        left_scroll.setMaximumWidth(560)

        # Right: visualization
        self.viz = VisualizationPanel()

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_scroll)
        splitter.addWidget(self.viz)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        self.setCentralWidget(splitter)

    # ==================================================================
    # Menu bar
    # ==================================================================

    def _build_menu_bar(self):
        mb = self.menuBar()

        # ---- File ----
        file_menu = mb.addMenu("&File")

        self.act_new = file_menu.addAction("&New Game")
        self.act_new.setShortcut(QKeySequence.New)

        self.act_open = file_menu.addAction("&Open…")
        self.act_open.setShortcut(QKeySequence.Open)

        file_menu.addSeparator()

        self.act_save = file_menu.addAction("&Save")
        self.act_save.setShortcut(QKeySequence.Save)

        self.act_save_as = file_menu.addAction("Save &As…")
        self.act_save_as.setShortcut(QKeySequence("Ctrl+Shift+S"))

        file_menu.addSeparator()

        export_menu = file_menu.addMenu("&Export")
        self.act_export_csv = export_menu.addAction("Export as CSV…")
        self.act_export_png = export_menu.addAction("Export as PNG…")
        self.act_export_pdf = export_menu.addAction("Export as PDF…")

        file_menu.addSeparator()

        # Recent games sub-menu
        self.recent_menu = file_menu.addMenu("Recent Games")
        self._rebuild_recent_menu()

        file_menu.addSeparator()
        self.act_exit = file_menu.addAction("E&xit")
        self.act_exit.setShortcut(QKeySequence("Alt+F4"))

        # ---- Edit ----
        edit_menu = mb.addMenu("&Edit")
        self.act_clear = edit_menu.addAction("&Clear All")
        self.act_clear.setShortcut(QKeySequence("Ctrl+Delete"))

        # ---- Help ----
        help_menu = mb.addMenu("&Help")
        self.act_about = help_menu.addAction("&About")

    # ==================================================================
    # Toolbar
    # ==================================================================

    def _build_toolbar(self):
        tb = self.addToolBar("Main")
        tb.setMovable(False)
        tb.setIconSize(QSize(20, 20))

        tb.addAction(self.act_new)
        tb.addAction(self.act_open)
        tb.addAction(self.act_save)
        tb.addSeparator()

        self.act_calculate = tb.addAction("⚡ Calculate")
        self.act_calculate.setToolTip("Compute Nash Equilibria (Enter)")

        tb.addSeparator()
        tb.addAction(self.act_export_csv)
        tb.addAction(self.act_export_png)
        tb.addAction(self.act_export_pdf)

    # ==================================================================
    # Status bar
    # ==================================================================

    def _build_status_bar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Ready — load a preset or enter payoff values")

    # ==================================================================
    # Signals
    # ==================================================================

    def _connect_signals(self):
        self.act_new.triggered.connect(self._on_new)
        self.act_open.triggered.connect(self._on_open)
        self.act_save.triggered.connect(self._on_save)
        self.act_save_as.triggered.connect(self._on_save_as)
        self.act_export_csv.triggered.connect(self._on_export_csv)
        self.act_export_png.triggered.connect(self._on_export_png)
        self.act_export_pdf.triggered.connect(self._on_export_pdf)
        self.act_exit.triggered.connect(self.close)
        self.act_clear.triggered.connect(self._on_clear)
        self.act_about.triggered.connect(self._on_about)
        self.act_calculate.triggered.connect(self._on_calculate)
        self.editor.calculateRequested.connect(self._on_calculate)

    # ==================================================================
    # Handlers
    # ==================================================================

    def _on_calculate(self):
        ok, msg = self.editor.validate()
        if not ok:
            QMessageBox.warning(self, "Validation Error", msg)
            self.status.showMessage(f"⚠ {msg}")
            return

        game = self.editor.get_game()
        self.status.showMessage("Calculating…")
        QApplication.processEvents()

        try:
            game.equilibria = compute_nash_equilibria(
                game.payoff_matrix_p1, game.payoff_matrix_p2
            )
            game.stats = analyze_game(game)
        except Exception as exc:
            QMessageBox.critical(self, "Calculation Error", str(exc))
            self.status.showMessage(f"❌ Calculation failed: {exc}")
            return

        # Update visualization
        self.viz.canvas.draw_heatmaps(
            game.payoff_matrix_p1,
            game.payoff_matrix_p2,
            game.strategy_labels_rows,
            game.strategy_labels_cols,
            game.equilibria,
        )

        # Update results
        self.results.update_results(
            game.equilibria,
            game.stats,
            game.strategy_labels_rows,
            game.strategy_labels_cols,
        )

        n_eq = len(game.equilibria)
        self.status.showMessage(
            f"✅ Found {n_eq} equilibri{'um' if n_eq == 1 else 'a'}"
        )
        self._unsaved = True
        self._update_title()

    # ---- File operations ------------------------------------------------

    def _on_new(self):
        if not self._confirm_discard():
            return
        self.editor.set_game(Game())
        self.viz.canvas._draw_placeholder()
        self.results.clear()
        self._current_path = None
        self._unsaved = False
        self._update_title()
        self.status.showMessage("New game created")

    def _on_open(self):
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Open Game", "", _GAME_FILTER)
        if not path:
            return
        try:
            game = Game.load(path)
            self.editor.set_game(game)
            self._current_path = path
            self._unsaved = False
            self._push_recent(path)
            self._update_title()
            self.status.showMessage(f"Opened {os.path.basename(path)}")

            # If game has equilibria, render them
            if game.equilibria:
                game.stats = analyze_game(game)
                self.viz.canvas.draw_heatmaps(
                    game.payoff_matrix_p1, game.payoff_matrix_p2,
                    game.strategy_labels_rows, game.strategy_labels_cols,
                    game.equilibria,
                )
                self.results.update_results(
                    game.equilibria, game.stats,
                    game.strategy_labels_rows, game.strategy_labels_cols,
                )
        except Exception as exc:
            QMessageBox.critical(self, "Open Error", str(exc))

    def _on_save(self):
        if self._current_path:
            self._save_to(self._current_path)
        else:
            self._on_save_as()

    def _on_save_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Game As", "", _GAME_FILTER)
        if path:
            if not path.endswith(".game"):
                path += ".game"
            self._save_to(path)

    def _save_to(self, path: str):
        try:
            game = self.editor.get_game()
            game.save(path)
            self._current_path = path
            self._unsaved = False
            self._push_recent(path)
            self._update_title()
            self.status.showMessage(f"Saved → {os.path.basename(path)}")
        except Exception as exc:
            QMessageBox.critical(self, "Save Error", str(exc))

    # ---- Export ---------------------------------------------------------

    def _on_export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "", "CSV Files (*.csv)")
        if path:
            try:
                game = self.editor.get_game()
                export_to_csv(game, path)
                self.status.showMessage(f"Exported CSV → {os.path.basename(path)}")
            except Exception as exc:
                QMessageBox.critical(self, "Export Error", str(exc))

    def _on_export_png(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export PNG", "", "PNG Images (*.png)")
        if path:
            try:
                export_to_png(self.viz.canvas.get_figure(), path)
                self.status.showMessage(f"Exported PNG → {os.path.basename(path)}")
            except Exception as exc:
                QMessageBox.critical(self, "Export Error", str(exc))

    def _on_export_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export PDF", "", "PDF Files (*.pdf)")
        if path:
            try:
                game = self.editor.get_game()
                export_to_pdf(game, self.viz.canvas.get_figure(), path)
                self.status.showMessage(f"Exported PDF → {os.path.basename(path)}")
            except Exception as exc:
                QMessageBox.critical(self, "Export Error", str(exc))

    # ---- Misc -----------------------------------------------------------

    def _on_clear(self):
        self.editor.set_game(Game())
        self.viz.canvas._draw_placeholder()
        self.results.clear()
        self._unsaved = False
        self._update_title()
        self.status.showMessage("Cleared")

    def _on_about(self):
        QMessageBox.about(
            self,
            "About Game Strategy Simulator",
            "<h2>Game Strategy Simulator</h2>"
            "<p>A professional game-theory toolkit for building, analyzing, "
            "and visualizing strategic interactions.</p>"
            "<p>Compute Nash Equilibria (pure &amp; mixed), view payoff "
            "heatmaps, and export results.</p>"
            "<hr>"
            "<p style='color:#888;'>Built with PyQt5 &bull; nashpy &bull; matplotlib</p>",
        )

    # ---- Recent games ---------------------------------------------------

    def _push_recent(self, path: str):
        if path in self._recent:
            self._recent.remove(path)
        self._recent.insert(0, path)
        self._recent = self._recent[:_MAX_RECENT]
        self._settings.setValue(_RECENT_GAMES_KEY, self._recent)
        self._rebuild_recent_menu()

    def _rebuild_recent_menu(self):
        self.recent_menu.clear()
        if not self._recent:
            act = self.recent_menu.addAction("(empty)")
            act.setEnabled(False)
            return
        for path in self._recent:
            act = self.recent_menu.addAction(os.path.basename(path))
            act.setData(path)
            act.triggered.connect(lambda checked, p=path: self._open_recent(p))

    def _open_recent(self, path: str):
        if not os.path.exists(path):
            QMessageBox.warning(self, "File Not Found", f"{path} no longer exists.")
            self._recent.remove(path)
            self._settings.setValue(_RECENT_GAMES_KEY, self._recent)
            self._rebuild_recent_menu()
            return
        if not self._confirm_discard():
            return
        try:
            game = Game.load(path)
            self.editor.set_game(game)
            self._current_path = path
            self._unsaved = False
            self._update_title()
            self.status.showMessage(f"Opened {os.path.basename(path)}")
        except Exception as exc:
            QMessageBox.critical(self, "Open Error", str(exc))

    # ---- Helpers --------------------------------------------------------

    def _update_title(self):
        name = os.path.basename(self._current_path) if self._current_path else "Untitled"
        dirty = " •" if self._unsaved else ""
        self.setWindowTitle(f"{name}{dirty} — Game Strategy Simulator")

    def _confirm_discard(self) -> bool:
        if not self._unsaved:
            return True
        reply = QMessageBox.question(
            self,
            "Unsaved Changes",
            "You have unsaved changes. Discard them?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        return reply == QMessageBox.Yes

    def closeEvent(self, event):
        if self._confirm_discard():
            event.accept()
        else:
            event.ignore()
