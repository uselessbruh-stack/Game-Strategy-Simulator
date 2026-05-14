"""
game_calculator.py – Nash equilibrium solver and game analysis utilities.

Provides functions for computing pure-strategy and mixed-strategy Nash
equilibria, identifying dominant strategies, and generating aggregate
game statistics.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

# nashpy is optional – degrade gracefully
try:
    import nashpy as nash

    _NASHPY_AVAILABLE = True
except ImportError:
    _NASHPY_AVAILABLE = False

from core.game_models import Equilibrium, Game, GameStats


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def validate_payoff_matrix(matrix) -> Tuple[bool, str]:
    """Return (True, 'OK') if *matrix* is a valid numeric 2-D array."""
    try:
        arr = np.asarray(matrix, dtype=float)
    except (ValueError, TypeError):
        return False, "Matrix contains non-numeric values."
    if arr.ndim != 2:
        return False, f"Expected 2-D matrix, got {arr.ndim}-D."
    if arr.size == 0:
        return False, "Matrix is empty."
    return True, "OK"


def get_pure_nash(A: np.ndarray, B: np.ndarray) -> List[Tuple[int, int]]:
    """Find all pure-strategy Nash equilibria via best-response intersection.

    Returns a list of (row, col) index tuples.
    """
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    m, n = A.shape
    # For each column, mark rows where P1's payoff is maximal
    best_rows = A == A.max(axis=0, keepdims=True)
    # For each row, mark columns where P2's payoff is maximal
    best_cols = B == B.max(axis=1, keepdims=True)
    equilibria: List[Tuple[int, int]] = []
    for i in range(m):
        for j in range(n):
            if best_rows[i, j] and best_cols[i, j]:
                equilibria.append((i, j))
    return equilibria


def get_mixed_nash(A: np.ndarray, B: np.ndarray) -> List[Tuple[np.ndarray, np.ndarray]]:
    """Compute mixed-strategy Nash equilibria using nashpy support enumeration.

    Returns a list of (p1_probs, p2_probs) tuples.  Returns an empty list
    if nashpy is not installed.
    """
    if not _NASHPY_AVAILABLE:
        return []
    try:
        game = nash.Game(A, B)
        eqs = list(game.support_enumeration())
        # Filter out degenerate / invalid results
        valid: List[Tuple[np.ndarray, np.ndarray]] = []
        for p1, p2 in eqs:
            if np.all(np.isfinite(p1)) and np.all(np.isfinite(p2)):
                valid.append((p1, p2))
        return valid
    except Exception:
        return []


def compute_nash_equilibria(A: np.ndarray, B: np.ndarray) -> List[Equilibrium]:
    """Compute all Nash equilibria (pure + mixed) and return Equilibrium objects."""
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    results: List[Equilibrium] = []

    # --- pure equilibria -------------------------------------------------------
    pure = get_pure_nash(A, B)
    for i, j in pure:
        m, n = A.shape
        p1_strat = np.zeros(m)
        p1_strat[i] = 1.0
        p2_strat = np.zeros(n)
        p2_strat[j] = 1.0
        results.append(
            Equilibrium(
                kind="pure",
                p1_strategy=p1_strat,
                p2_strategy=p2_strat,
                p1_payoff=float(A[i, j]),
                p2_payoff=float(B[i, j]),
            )
        )

    # --- mixed equilibria ------------------------------------------------------
    mixed = get_mixed_nash(A, B)
    for p1, p2 in mixed:
        # Skip duplicates that correspond to pure equilibria already found
        if _is_pure(p1) and _is_pure(p2):
            idx = (int(np.argmax(p1)), int(np.argmax(p2)))
            if idx in pure:
                continue
        p1_payoff = float(p1 @ A @ p2)
        p2_payoff = float(p1 @ B @ p2)
        results.append(
            Equilibrium(
                kind="mixed",
                p1_strategy=np.round(p1, 6),
                p2_strategy=np.round(p2, 6),
                p1_payoff=round(p1_payoff, 6),
                p2_payoff=round(p2_payoff, 6),
            )
        )
    return results


def find_dominant_strategies(
    A: np.ndarray, B: np.ndarray, row_labels: List[str], col_labels: List[str]
) -> Tuple[Optional[str], Optional[str]]:
    """Return labels of strictly dominant strategies for each player, or None."""
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    m, n = A.shape

    # P1: row i dominates row k if A[i,j] > A[k,j] for all j
    p1_dom = None
    for i in range(m):
        if all(
            np.all(A[i, :] > A[k, :]) for k in range(m) if k != i
        ):
            p1_dom = row_labels[i] if i < len(row_labels) else f"Row {i}"
            break

    # P2: col j dominates col l if B[i,j] > B[i,l] for all i
    p2_dom = None
    for j in range(n):
        if all(
            np.all(B[:, j] > B[:, l]) for l in range(n) if l != j
        ):
            p2_dom = col_labels[j] if j < len(col_labels) else f"Col {j}"
            break

    return p1_dom, p2_dom


def analyze_game(game: Game) -> GameStats:
    """Produce aggregate statistics for *game*."""
    A, B = game.payoff_matrix_p1, game.payoff_matrix_p2
    p1_dom, p2_dom = find_dominant_strategies(
        A, B, game.strategy_labels_rows, game.strategy_labels_cols
    )
    is_symmetric = bool(np.allclose(A, B.T))
    is_zero_sum = bool(np.allclose(A + B, 0))
    return GameStats(
        p1_payoff_min=float(np.min(A)),
        p1_payoff_max=float(np.max(A)),
        p2_payoff_min=float(np.min(B)),
        p2_payoff_max=float(np.max(B)),
        is_symmetric=is_symmetric,
        is_zero_sum=is_zero_sum,
        p1_dominant=p1_dom,
        p2_dominant=p2_dom,
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _is_pure(strategy: np.ndarray, tol: float = 1e-6) -> bool:
    """True if the probability vector is concentrated on a single action."""
    return bool(np.max(strategy) > 1.0 - tol)
