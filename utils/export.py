"""
export.py – Export helpers for CSV, PNG, and PDF output.
"""

from __future__ import annotations

import csv
import io
from typing import Optional

import numpy as np

from core.game_models import Game

# matplotlib is imported lazily inside functions that need it so the
# module can be imported without a display back-end during testing.


def export_to_csv(game: Game, filepath: str) -> None:
    """Write the game matrices and equilibria summary to a CSV file."""
    A, B = game.payoff_matrix_p1, game.payoff_matrix_p2
    m, n = A.shape

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Game Name", game.name])
        w.writerow([])

        # P1 matrix
        w.writerow(["Player 1 Payoff Matrix"])
        w.writerow([""] + game.strategy_labels_cols)
        for i in range(m):
            w.writerow([game.strategy_labels_rows[i]] + [str(v) for v in A[i]])
        w.writerow([])

        # P2 matrix
        w.writerow(["Player 2 Payoff Matrix"])
        w.writerow([""] + game.strategy_labels_cols)
        for i in range(m):
            w.writerow([game.strategy_labels_rows[i]] + [str(v) for v in B[i]])
        w.writerow([])

        # Equilibria
        w.writerow(["Nash Equilibria"])
        if not game.equilibria:
            w.writerow(["No equilibria computed."])
        for eq in game.equilibria:
            w.writerow([
                eq.kind.capitalize(),
                f"P1: {np.round(eq.p1_strategy, 4).tolist()}",
                f"P2: {np.round(eq.p2_strategy, 4).tolist()}",
                f"Payoffs: ({eq.p1_payoff}, {eq.p2_payoff})",
            ])


def export_to_png(figure, filepath: str, dpi: int = 200) -> None:
    """Save a matplotlib *figure* to a PNG file."""
    figure.savefig(filepath, dpi=dpi, bbox_inches="tight", facecolor=figure.get_facecolor())


def export_to_pdf(game: Game, figure, filepath: str) -> None:
    """Generate a one-page PDF containing the heatmap and a text summary."""
    from matplotlib.backends.backend_pdf import PdfPages

    with PdfPages(filepath) as pdf:
        # Page 1: heatmap figure
        pdf.savefig(figure, bbox_inches="tight", facecolor=figure.get_facecolor())

        # Page 2: text summary
        import matplotlib.pyplot as plt

        fig_txt, ax = plt.subplots(figsize=(8.5, 11))
        ax.axis("off")

        lines = [f"Game: {game.name}", ""]
        A, B = game.payoff_matrix_p1, game.payoff_matrix_p2
        lines.append("Player 1 Payoff Matrix:")
        lines.append(str(A))
        lines.append("")
        lines.append("Player 2 Payoff Matrix:")
        lines.append(str(B))
        lines.append("")
        lines.append("Nash Equilibria:")
        if not game.equilibria:
            lines.append("  No equilibria computed.")
        for idx, eq in enumerate(game.equilibria, 1):
            lines.append(
                f"  {idx}. [{eq.kind.capitalize()}] "
                f"P1={np.round(eq.p1_strategy, 4).tolist()}  "
                f"P2={np.round(eq.p2_strategy, 4).tolist()}  "
                f"Payoffs=({eq.p1_payoff}, {eq.p2_payoff})"
            )

        ax.text(
            0.05, 0.95, "\n".join(lines),
            transform=ax.transAxes,
            fontsize=10,
            verticalalignment="top",
            fontfamily="monospace",
            color="white",
        )
        fig_txt.patch.set_facecolor("#1a1a2e")
        pdf.savefig(fig_txt, bbox_inches="tight", facecolor=fig_txt.get_facecolor())
        plt.close(fig_txt)
