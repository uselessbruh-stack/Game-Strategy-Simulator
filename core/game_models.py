"""
game_models.py – Data structures for representing game-theory games.

Provides the Game dataclass used throughout the application for storing
payoff matrices, strategy labels, and computed equilibria.  Supports
JSON serialization for save / load functionality.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


@dataclass
class Equilibrium:
    """Represents a single Nash equilibrium (pure or mixed)."""

    kind: str  # "pure" or "mixed"
    p1_strategy: np.ndarray  # probability distribution over P1 strategies
    p2_strategy: np.ndarray  # probability distribution over P2 strategies
    p1_payoff: Optional[float] = None
    p2_payoff: Optional[float] = None

    # --- serialization helpers ---------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        return {
            "kind": self.kind,
            "p1_strategy": self.p1_strategy.tolist(),
            "p2_strategy": self.p2_strategy.tolist(),
            "p1_payoff": self.p1_payoff,
            "p2_payoff": self.p2_payoff,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Equilibrium":
        return cls(
            kind=d["kind"],
            p1_strategy=np.array(d["p1_strategy"]),
            p2_strategy=np.array(d["p2_strategy"]),
            p1_payoff=d.get("p1_payoff"),
            p2_payoff=d.get("p2_payoff"),
        )


@dataclass
class GameStats:
    """Aggregate statistics about a game."""

    p1_payoff_min: float = 0.0
    p1_payoff_max: float = 0.0
    p2_payoff_min: float = 0.0
    p2_payoff_max: float = 0.0
    is_symmetric: bool = False
    is_zero_sum: bool = False
    p1_dominant: Optional[str] = None  # label of dominant strategy or None
    p2_dominant: Optional[str] = None


@dataclass
class Game:
    """Full representation of a two-player normal-form game."""

    name: str = "Untitled Game"
    payoff_matrix_p1: np.ndarray = field(default_factory=lambda: np.zeros((2, 2)))
    payoff_matrix_p2: np.ndarray = field(default_factory=lambda: np.zeros((2, 2)))
    strategy_labels_rows: List[str] = field(default_factory=lambda: ["R1", "R2"])
    strategy_labels_cols: List[str] = field(default_factory=lambda: ["C1", "C2"])
    equilibria: List[Equilibrium] = field(default_factory=list)
    stats: Optional[GameStats] = None

    # --- validation --------------------------------------------------------------

    def validate(self) -> Tuple[bool, str]:
        """Check that both matrices have matching shapes and labels align."""
        a, b = self.payoff_matrix_p1, self.payoff_matrix_p2
        if a.shape != b.shape:
            return False, "P1 and P2 payoff matrices must have the same shape."
        m, n = a.shape
        if len(self.strategy_labels_rows) != m:
            return False, f"Expected {m} row labels, got {len(self.strategy_labels_rows)}."
        if len(self.strategy_labels_cols) != n:
            return False, f"Expected {n} column labels, got {len(self.strategy_labels_cols)}."
        return True, "OK"

    # --- serialization -----------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "payoff_matrix_p1": self.payoff_matrix_p1.tolist(),
            "payoff_matrix_p2": self.payoff_matrix_p2.tolist(),
            "strategy_labels_rows": self.strategy_labels_rows,
            "strategy_labels_cols": self.strategy_labels_cols,
            "equilibria": [eq.to_dict() for eq in self.equilibria],
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Game":
        eqs = [Equilibrium.from_dict(e) for e in d.get("equilibria", [])]
        return cls(
            name=d.get("name", "Untitled Game"),
            payoff_matrix_p1=np.array(d["payoff_matrix_p1"]),
            payoff_matrix_p2=np.array(d["payoff_matrix_p2"]),
            strategy_labels_rows=d.get("strategy_labels_rows", []),
            strategy_labels_cols=d.get("strategy_labels_cols", []),
            equilibria=eqs,
        )

    def save(self, filepath: str) -> None:
        """Persist to a .game JSON file."""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, filepath: str) -> "Game":
        """Load from a .game JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))
