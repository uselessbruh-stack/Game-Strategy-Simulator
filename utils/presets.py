"""
presets.py – Built-in classic game-theory games.

Each preset returns a fresh Game instance so the editor can mutate it
without affecting the originals.
"""

from __future__ import annotations

from typing import Callable, Dict

import numpy as np

from core.game_models import Game


def _prisoners_dilemma() -> Game:
    return Game(
        name="Prisoner's Dilemma",
        payoff_matrix_p1=np.array([[-1, -3], [0, -2]], dtype=float),
        payoff_matrix_p2=np.array([[-1, 0], [-3, -2]], dtype=float),
        strategy_labels_rows=["Cooperate", "Defect"],
        strategy_labels_cols=["Cooperate", "Defect"],
    )


def _battle_of_the_sexes() -> Game:
    return Game(
        name="Battle of the Sexes",
        payoff_matrix_p1=np.array([[3, 0], [0, 2]], dtype=float),
        payoff_matrix_p2=np.array([[2, 0], [0, 3]], dtype=float),
        strategy_labels_rows=["Opera", "Football"],
        strategy_labels_cols=["Opera", "Football"],
    )


def _coordination_game() -> Game:
    return Game(
        name="Coordination Game",
        payoff_matrix_p1=np.array([[2, 0], [0, 1]], dtype=float),
        payoff_matrix_p2=np.array([[2, 0], [0, 1]], dtype=float),
        strategy_labels_rows=["A", "B"],
        strategy_labels_cols=["A", "B"],
    )


def _stag_hunt() -> Game:
    return Game(
        name="Stag Hunt",
        payoff_matrix_p1=np.array([[4, 0], [3, 3]], dtype=float),
        payoff_matrix_p2=np.array([[4, 3], [0, 3]], dtype=float),
        strategy_labels_rows=["Stag", "Hare"],
        strategy_labels_cols=["Stag", "Hare"],
    )


def _matching_pennies() -> Game:
    return Game(
        name="Matching Pennies",
        payoff_matrix_p1=np.array([[1, -1], [-1, 1]], dtype=float),
        payoff_matrix_p2=np.array([[-1, 1], [1, -1]], dtype=float),
        strategy_labels_rows=["Heads", "Tails"],
        strategy_labels_cols=["Heads", "Tails"],
    )


def _hawk_dove() -> Game:
    return Game(
        name="Hawk-Dove",
        payoff_matrix_p1=np.array([[-1, 2], [0, 1]], dtype=float),
        payoff_matrix_p2=np.array([[-1, 0], [2, 1]], dtype=float),
        strategy_labels_rows=["Hawk", "Dove"],
        strategy_labels_cols=["Hawk", "Dove"],
    )


# Ordered mapping name → factory function
PRESETS: Dict[str, Callable[[], Game]] = {
    "Prisoner's Dilemma": _prisoners_dilemma,
    "Battle of the Sexes": _battle_of_the_sexes,
    "Coordination Game": _coordination_game,
    "Stag Hunt": _stag_hunt,
    "Matching Pennies": _matching_pennies,
    "Hawk-Dove": _hawk_dove,
}


def get_preset_names():
    """Return an ordered list of available preset names."""
    return list(PRESETS.keys())


def load_preset(name: str) -> Game:
    """Return a fresh Game instance for the given preset name."""
    if name not in PRESETS:
        raise KeyError(f"Unknown preset: {name}")
    return PRESETS[name]()
