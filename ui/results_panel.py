"""
results_panel.py – Scrollable widget displaying Nash equilibria and game statistics.
"""

from __future__ import annotations

from typing import List, Optional

import numpy as np
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QFrame,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core.game_models import Equilibrium, GameStats


class ResultsPanel(QWidget):
    """Displays equilibria, game statistics, and strategy recommendations."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(260)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)

        self._layout = QVBoxLayout(self)
        self._layout.setAlignment(Qt.AlignTop)
        self._layout.setSpacing(10)
        self._layout.setContentsMargins(10, 10, 10, 10)

        self._show_placeholder()

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def update_results(
        self,
        equilibria: List[Equilibrium],
        stats: Optional[GameStats],
        row_labels: List[str],
        col_labels: List[str],
    ) -> None:
        self._clear()

        # Header
        self._add_section_title("⚡  Nash Equilibria")

        if not equilibria:
            self._add_info_card("No Nash equilibria found for this game.")
        else:
            pure = [e for e in equilibria if e.kind == "pure"]
            mixed = [e for e in equilibria if e.kind == "mixed"]

            if pure:
                self._add_subsection("Pure Strategy")
                for idx, eq in enumerate(pure, 1):
                    i = int(np.argmax(eq.p1_strategy))
                    j = int(np.argmax(eq.p2_strategy))
                    rl = row_labels[i] if i < len(row_labels) else f"Row {i}"
                    cl = col_labels[j] if j < len(col_labels) else f"Col {j}"
                    self._add_equilibrium_card(
                        f"#{idx}  ({rl},  {cl})",
                        f"Payoffs:  P1 = {eq.p1_payoff}   P2 = {eq.p2_payoff}",
                        accent="#4fc3f7",
                    )

            if mixed:
                self._add_subsection("Mixed Strategy")
                for idx, eq in enumerate(mixed, 1):
                    p1_probs = ", ".join(
                        f"{row_labels[k] if k < len(row_labels) else k}: {v:.3f}"
                        for k, v in enumerate(eq.p1_strategy) if v > 1e-6
                    )
                    p2_probs = ", ".join(
                        f"{col_labels[k] if k < len(col_labels) else k}: {v:.3f}"
                        for k, v in enumerate(eq.p2_strategy) if v > 1e-6
                    )
                    self._add_equilibrium_card(
                        f"#{idx}  Mixed NE",
                        f"P1: [{p1_probs}]\nP2: [{p2_probs}]\n"
                        f"Payoffs:  P1 = {eq.p1_payoff}   P2 = {eq.p2_payoff}",
                        accent="#ffb74d",
                    )

        # Statistics
        if stats:
            self._add_section_title("📊  Game Statistics")
            stat_lines = []
            stat_lines.append(f"P1 payoff range:  {stats.p1_payoff_min}  →  {stats.p1_payoff_max}")
            stat_lines.append(f"P2 payoff range:  {stats.p2_payoff_min}  →  {stats.p2_payoff_max}")
            if stats.is_zero_sum:
                stat_lines.append("⚖️  Zero-sum game")
            if stats.is_symmetric:
                stat_lines.append("🔄  Symmetric game")
            if stats.p1_dominant:
                stat_lines.append(f"P1 dominant strategy:  {stats.p1_dominant}")
            if stats.p2_dominant:
                stat_lines.append(f"P2 dominant strategy:  {stats.p2_dominant}")
            self._add_info_card("\n".join(stat_lines))

        # Recommendations
        self._add_section_title("💡  Recommendations")
        self._add_info_card(self._build_recommendation(equilibria, stats))

        self._layout.addStretch()

    def clear(self) -> None:
        self._clear()
        self._show_placeholder()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _clear(self):
        while self._layout.count():
            item = self._layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def _show_placeholder(self):
        lbl = QLabel("Results will appear here\nafter you calculate equilibria.")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color: #555566; font-style: italic; padding: 30px;")
        self._layout.addWidget(lbl)

    def _add_section_title(self, text: str):
        lbl = QLabel(text)
        lbl.setObjectName("sectionTitle")
        font = lbl.font()
        font.setPointSize(12)
        font.setBold(True)
        lbl.setFont(font)
        lbl.setStyleSheet("color: #ffffff; padding: 6px 0px 2px 0px;")
        self._layout.addWidget(lbl)

    def _add_subsection(self, text: str):
        lbl = QLabel(text)
        lbl.setStyleSheet(
            "color: #e94560; font-weight: 600; font-size: 12px; padding: 4px 0px;"
        )
        self._layout.addWidget(lbl)

    def _add_equilibrium_card(self, title: str, body: str, accent: str = "#4fc3f7"):
        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: #16213e; border-left: 3px solid {accent}; "
            f"border-radius: 6px; padding: 10px; }}"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(10, 8, 10, 8)
        card_layout.setSpacing(4)

        t = QLabel(title)
        t.setStyleSheet(f"color: {accent}; font-weight: 700; font-size: 13px; background: transparent;")
        card_layout.addWidget(t)

        b = QLabel(body)
        b.setWordWrap(True)
        b.setStyleSheet("color: #c8c8d0; font-size: 12px; background: transparent;")
        card_layout.addWidget(b)

        self._layout.addWidget(card)

    def _add_info_card(self, text: str):
        card = QFrame()
        card.setStyleSheet(
            "QFrame { background-color: #16213e; border-radius: 6px; padding: 10px; }"
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setStyleSheet("color: #c8c8d0; font-size: 12px; background: transparent;")
        layout.addWidget(lbl)
        self._layout.addWidget(card)

    @staticmethod
    def _build_recommendation(equilibria: List[Equilibrium], stats: Optional[GameStats]) -> str:
        if not equilibria:
            return (
                "No Nash equilibrium exists in pure or mixed strategies for this game. "
                "Consider checking your payoff values."
            )
        parts = []
        pure = [e for e in equilibria if e.kind == "pure"]
        mixed = [e for e in equilibria if e.kind == "mixed"]
        if len(pure) == 1:
            parts.append("There is a unique pure-strategy equilibrium — a strong prediction for rational play.")
        elif len(pure) > 1:
            parts.append(
                f"Multiple pure-strategy equilibria ({len(pure)}) exist. "
                "Coordination or focal-point reasoning may be needed."
            )
        if mixed:
            parts.append(
                f"{len(mixed)} mixed-strategy equilibri{'um' if len(mixed) == 1 else 'a'} found. "
                "Players randomize over strategies."
            )
        if stats:
            if stats.is_zero_sum:
                parts.append("This is a zero-sum game: one player's gain is the other's loss.")
            if stats.p1_dominant:
                parts.append(f"Player 1 has a dominant strategy: {stats.p1_dominant}.")
            if stats.p2_dominant:
                parts.append(f"Player 2 has a dominant strategy: {stats.p2_dominant}.")
        return "  ".join(parts) if parts else "Analysis complete."
