"""
visualization.py – Embedded matplotlib canvas for payoff heatmaps.

Renders dual heatmaps (Player 1 / Player 2) with Nash equilibrium
overlays, strategy labels, and colour bars.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

import numpy as np
from matplotlib.backends.backend_qt5agg import (
    FigureCanvasQTAgg as FigureCanvas,
    NavigationToolbar2QT as NavigationToolbar,
)
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QVBoxLayout, QWidget

from core.game_models import Equilibrium


class MplCanvas(FigureCanvas):
    """A matplotlib FigureCanvas that can draw side-by-side heatmaps."""

    # Colour map presets: (P1 cmap, P2 cmap, bg, text, annotation, grid)
    THEMES = {
        "default": ("Blues", "Oranges", "#0f0f1a", "#e0e0e0", "#ffffff", "#16213e"),
        "colorblind": ("cividis", "plasma", "#0f0f1a", "#e0e0e0", "#ffffff", "#16213e"),
    }

    def __init__(self, parent=None, width=10, height=5):
        self.fig = Figure(figsize=(width, height), facecolor="#0f0f1a")
        super().__init__(self.fig)
        self.setParent(parent)
        self._theme = "default"
        self._draw_placeholder()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def draw_heatmaps(
        self,
        A: np.ndarray,
        B: np.ndarray,
        row_labels: List[str],
        col_labels: List[str],
        equilibria: Optional[List[Equilibrium]] = None,
    ) -> None:
        """Render two heatmaps side-by-side with optional equilibrium overlay."""
        cmap1, cmap2, bg, txt, ann, grid = self.THEMES[self._theme]
        self.fig.clear()
        self.fig.set_facecolor(bg)

        ax1 = self.fig.add_subplot(1, 2, 1)
        ax2 = self.fig.add_subplot(1, 2, 2)

        self._render_matrix(ax1, A, row_labels, col_labels, "Player 1 Payoffs",
                            cmap1, bg, txt, ann, grid)
        self._render_matrix(ax2, B, row_labels, col_labels, "Player 2 Payoffs",
                            cmap2, bg, txt, ann, grid)

        # Equilibrium overlays
        if equilibria:
            pure_cells = self._extract_pure_cells(equilibria)
            for i, j in pure_cells:
                self._highlight_cell(ax1, i, j)
                self._highlight_cell(ax2, i, j)

        self.fig.tight_layout(pad=2.0)
        self.draw()

    def set_theme(self, theme_name: str) -> None:
        self._theme = theme_name if theme_name in self.THEMES else "default"

    def get_figure(self) -> Figure:
        return self.fig

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _draw_placeholder(self):
        self.fig.clear()
        self.fig.set_facecolor("#0f0f1a")
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("#0f0f1a")
        ax.text(
            0.5, 0.5,
            "Load a preset or enter payoff values\nthen click  ⚡ Calculate",
            ha="center", va="center",
            fontsize=14, color="#555566",
            fontstyle="italic",
            transform=ax.transAxes,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        self.draw()

    def _render_matrix(self, ax, matrix, row_labels, col_labels, title,
                       cmap, bg, txt, ann, grid):
        m, n = matrix.shape
        im = ax.imshow(matrix, cmap=cmap, aspect="auto")

        # Annotations
        for i in range(m):
            for j in range(n):
                val = matrix[i, j]
                # Pick contrasting text color
                norm_val = (val - matrix.min()) / (matrix.max() - matrix.min() + 1e-9)
                text_color = "#000000" if norm_val > 0.65 else ann
                ax.text(j, i, f"{val:g}", ha="center", va="center",
                        fontsize=13, fontweight="bold", color=text_color)

        ax.set_xticks(range(n))
        ax.set_yticks(range(m))
        ax.set_xticklabels(col_labels, fontsize=11, color=txt)
        ax.set_yticklabels(row_labels, fontsize=11, color=txt)
        ax.set_title(title, fontsize=13, fontweight="bold", color=txt, pad=10)
        ax.set_facecolor(bg)
        ax.tick_params(colors=txt, length=0)

        # Colour bar
        cbar = self.fig.colorbar(im, ax=ax, fraction=0.046, pad=0.06)
        cbar.ax.yaxis.set_tick_params(color=txt)
        cbar.outline.set_edgecolor(grid)
        for label in cbar.ax.get_yticklabels():
            label.set_color(txt)
            label.set_fontsize(10)

        # Gridlines
        for edge in ("top", "bottom", "left", "right"):
            ax.spines[edge].set_color(grid)
            ax.spines[edge].set_linewidth(1)

    def _highlight_cell(self, ax, row: int, col: int):
        """Draw a star marker and bold border around an equilibrium cell."""
        rect = ax.add_patch(
            __import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
                (col - 0.5, row - 0.5), 1, 1,
                linewidth=2.5, edgecolor="#e94560",
                facecolor="none", linestyle="--",
            )
        )
        ax.plot(col, row, marker="*", markersize=18, color="#e94560",
                markeredgecolor="#ff7b93", markeredgewidth=0.8, zorder=5)

    @staticmethod
    def _extract_pure_cells(equilibria: List[Equilibrium]) -> List[Tuple[int, int]]:
        cells = []
        for eq in equilibria:
            if eq.kind == "pure":
                i = int(np.argmax(eq.p1_strategy))
                j = int(np.argmax(eq.p2_strategy))
                cells.append((i, j))
        return cells


class VisualizationPanel(QWidget):
    """Container widget housing the MplCanvas and its navigation toolbar."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.canvas = MplCanvas(self, width=10, height=5)
        self.toolbar = NavigationToolbar(self.canvas, self)
        self.toolbar.setStyleSheet(
            "QToolBar { background: #1a1a2e; border: none; }"
            "QToolButton { color: #c0c0c0; }"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)
