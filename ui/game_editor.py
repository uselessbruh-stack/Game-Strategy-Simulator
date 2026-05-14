"""
game_editor.py – Widget for editing payoff matrices, selecting game size,
loading presets, and triggering calculations.
"""

from __future__ import annotations

from typing import List, Optional

import numpy as np
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QDoubleValidator, QFont
from PyQt5.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.game_models import Game
from utils.presets import get_preset_names, load_preset


class GameEditor(QWidget):
    """Left-panel editor for game matrices, labels, size, and presets."""

    # Emitted when the user clicks "Calculate"
    calculateRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self._build_ui()
        self._connect_signals()
        # Initialise to 2×2 blank
        self._apply_size(2, 2)

    # ==================================================================
    # Public API
    # ==================================================================

    def get_game(self) -> Game:
        """Read the current editor state into a Game object."""
        m, n = self._rows(), self._cols()
        A = self._read_matrix(self.table_p1, m, n)
        B = self._read_matrix(self.table_p2, m, n)
        return Game(
            name="Custom Game",
            payoff_matrix_p1=A,
            payoff_matrix_p2=B,
            strategy_labels_rows=self._read_row_labels(m),
            strategy_labels_cols=self._read_col_labels(n),
        )

    def set_game(self, game: Game) -> None:
        """Populate the editor from a Game object."""
        m, n = game.payoff_matrix_p1.shape
        self.spin_rows.blockSignals(True)
        self.spin_cols.blockSignals(True)
        self.spin_rows.setValue(m)
        self.spin_cols.setValue(n)
        self.spin_rows.blockSignals(False)
        self.spin_cols.blockSignals(False)
        self._apply_size(m, n)
        self._write_matrix(self.table_p1, game.payoff_matrix_p1)
        self._write_matrix(self.table_p2, game.payoff_matrix_p2)
        self._write_row_labels(game.strategy_labels_rows)
        self._write_col_labels(game.strategy_labels_cols)
        self._update_size_combo(m, n)

    def validate(self) -> tuple[bool, str]:
        """Return (ok, message) after checking all cells are numeric."""
        m, n = self._rows(), self._cols()
        for label, table in [("Player 1", self.table_p1), ("Player 2", self.table_p2)]:
            for i in range(m):
                for j in range(n):
                    item = table.item(i, j)
                    text = item.text().strip() if item else ""
                    if text == "":
                        return False, f"{label} cell ({i+1}, {j+1}) is empty."
                    try:
                        float(text)
                    except ValueError:
                        return False, f"{label} cell ({i+1}, {j+1}) is not a number."
        return True, "OK"

    # ==================================================================
    # UI Construction
    # ==================================================================

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(10)

        # ---- Size selector ----
        size_group = QGroupBox("Game Size")
        size_lay = QHBoxLayout(size_group)

        self.combo_size = QComboBox()
        self.combo_size.addItems(["2 × 2", "3 × 3", "4 × 4", "Custom"])
        size_lay.addWidget(self.combo_size)

        self.spin_rows = QSpinBox()
        self.spin_rows.setRange(2, 10)
        self.spin_rows.setValue(2)
        self.spin_rows.setPrefix("Rows: ")
        self.spin_rows.setVisible(False)
        size_lay.addWidget(self.spin_rows)

        self.spin_cols = QSpinBox()
        self.spin_cols.setRange(2, 10)
        self.spin_cols.setValue(2)
        self.spin_cols.setPrefix("Cols: ")
        self.spin_cols.setVisible(False)
        size_lay.addWidget(self.spin_cols)

        root.addWidget(size_group)

        # ---- Presets ----
        preset_group = QGroupBox("Preset Games")
        preset_lay = QHBoxLayout(preset_group)
        self.combo_preset = QComboBox()
        self.combo_preset.addItem("— Select Preset —")
        self.combo_preset.addItems(get_preset_names())
        self.combo_preset.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        preset_lay.addWidget(self.combo_preset)
        root.addWidget(preset_group)

        # ---- Strategy labels ----
        labels_group = QGroupBox("Strategy Labels")
        labels_lay = QVBoxLayout(labels_group)

        row_lbl_lay = QHBoxLayout()
        row_lbl_lay.addWidget(QLabel("Row strategies:"))
        self.edit_row_labels = QLineEdit("R1, R2")
        self.edit_row_labels.setPlaceholderText("Comma-separated row labels")
        row_lbl_lay.addWidget(self.edit_row_labels)
        labels_lay.addLayout(row_lbl_lay)

        col_lbl_lay = QHBoxLayout()
        col_lbl_lay.addWidget(QLabel("Col strategies:"))
        self.edit_col_labels = QLineEdit("C1, C2")
        self.edit_col_labels.setPlaceholderText("Comma-separated col labels")
        col_lbl_lay.addWidget(self.edit_col_labels)
        labels_lay.addLayout(col_lbl_lay)

        root.addWidget(labels_group)

        # ---- Payoff matrices ----
        matrices_group = QGroupBox("Payoff Matrices")
        mat_lay = QVBoxLayout(matrices_group)

        # Player 1
        p1_header = QLabel("Player 1")
        p1_header.setStyleSheet("color: #4fc3f7; font-weight: 700; font-size: 13px;")
        mat_lay.addWidget(p1_header)
        self.table_p1 = QTableWidget(2, 2)
        self._style_table(self.table_p1)
        mat_lay.addWidget(self.table_p1)

        # Player 2
        p2_header = QLabel("Player 2")
        p2_header.setStyleSheet("color: #ffb74d; font-weight: 700; font-size: 13px;")
        mat_lay.addWidget(p2_header)
        self.table_p2 = QTableWidget(2, 2)
        self._style_table(self.table_p2)
        mat_lay.addWidget(self.table_p2)

        root.addWidget(matrices_group)

        # ---- Calculate button ----
        self.btn_calculate = QPushButton("⚡  Calculate Nash Equilibria")
        self.btn_calculate.setObjectName("calculateBtn")
        self.btn_calculate.setCursor(Qt.PointingHandCursor)
        root.addWidget(self.btn_calculate)



    # ==================================================================
    # Signals
    # ==================================================================

    def _connect_signals(self):
        self.combo_size.currentIndexChanged.connect(self._on_size_combo_changed)
        self.spin_rows.valueChanged.connect(self._on_spin_changed)
        self.spin_cols.valueChanged.connect(self._on_spin_changed)
        self.combo_preset.currentIndexChanged.connect(self._on_preset_changed)
        self.btn_calculate.clicked.connect(self.calculateRequested.emit)
        self.edit_row_labels.editingFinished.connect(self._on_labels_changed)
        self.edit_col_labels.editingFinished.connect(self._on_labels_changed)

    def _on_size_combo_changed(self, index: int):
        sizes = {0: (2, 2), 1: (3, 3), 2: (4, 4)}
        if index in sizes:
            r, c = sizes[index]
            self.spin_rows.setVisible(False)
            self.spin_cols.setVisible(False)
            self.spin_rows.blockSignals(True)
            self.spin_cols.blockSignals(True)
            self.spin_rows.setValue(r)
            self.spin_cols.setValue(c)
            self.spin_rows.blockSignals(False)
            self.spin_cols.blockSignals(False)
            self._apply_size(r, c)
        else:
            # Custom
            self.spin_rows.setVisible(True)
            self.spin_cols.setVisible(True)

    def _on_spin_changed(self):
        self._apply_size(self.spin_rows.value(), self.spin_cols.value())

    def _on_preset_changed(self, index: int):
        if index <= 0:
            return
        name = self.combo_preset.currentText()
        try:
            game = load_preset(name)
            self.set_game(game)
        except KeyError:
            pass

    def _on_labels_changed(self):
        m, n = self._rows(), self._cols()
        row_labels = self._read_row_labels(m)
        col_labels = self._read_col_labels(n)
        self._set_table_headers(self.table_p1, row_labels, col_labels)
        self._set_table_headers(self.table_p2, row_labels, col_labels)

    # ==================================================================
    # Helpers
    # ==================================================================

    def _rows(self) -> int:
        return self.table_p1.rowCount()

    def _cols(self) -> int:
        return self.table_p1.columnCount()

    def _apply_size(self, rows: int, cols: int):
        """Resize both tables, preserving existing data where possible."""
        for table in (self.table_p1, self.table_p2):
            old_rows, old_cols = table.rowCount(), table.columnCount()
            # Save existing data
            data = {}
            for i in range(old_rows):
                for j in range(old_cols):
                    item = table.item(i, j)
                    if item and item.text().strip():
                        data[(i, j)] = item.text()
            table.setRowCount(rows)
            table.setColumnCount(cols)
            # Fill cells
            for i in range(rows):
                for j in range(cols):
                    if (i, j) in data:
                        self._set_cell(table, i, j, data[(i, j)])
                    elif table.item(i, j) is None:
                        self._set_cell(table, i, j, "0")

        # Update label fields to match new size
        cur_row = self._read_row_labels(rows)
        cur_col = self._read_col_labels(cols)
        while len(cur_row) < rows:
            cur_row.append(f"R{len(cur_row)+1}")
        while len(cur_col) < cols:
            cur_col.append(f"C{len(cur_col)+1}")
        cur_row = cur_row[:rows]
        cur_col = cur_col[:cols]
        self.edit_row_labels.setText(", ".join(cur_row))
        self.edit_col_labels.setText(", ".join(cur_col))
        self._set_table_headers(self.table_p1, cur_row, cur_col)
        self._set_table_headers(self.table_p2, cur_row, cur_col)
        self._update_table_height(self.table_p1)
        self._update_table_height(self.table_p2)

    def _update_table_height(self, table: QTableWidget):
        """Set table fixed height to exactly fit its rows + header."""
        row_h = table.verticalHeader().defaultSectionSize()
        header_h = table.horizontalHeader().height() if table.horizontalHeader().isVisible() else 30
        total = header_h + row_h * table.rowCount() + 4  # +4 for borders
        table.setFixedHeight(total)


    def _style_table(self, table: QTableWidget):
        table.setAlternatingRowColors(True)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        table.verticalHeader().setDefaultSectionSize(38)
        table.setMinimumHeight(90)
        table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._update_table_height(table)

    def _set_cell(self, table: QTableWidget, row: int, col: int, value: str):
        item = QTableWidgetItem(value)
        item.setTextAlignment(Qt.AlignCenter)
        table.setItem(row, col, item)

    def _set_table_headers(self, table: QTableWidget, row_labels: list, col_labels: list):
        table.setHorizontalHeaderLabels(col_labels[:table.columnCount()])
        table.setVerticalHeaderLabels(row_labels[:table.rowCount()])

    def _read_matrix(self, table: QTableWidget, m: int, n: int) -> np.ndarray:
        arr = np.zeros((m, n))
        for i in range(m):
            for j in range(n):
                item = table.item(i, j)
                try:
                    arr[i, j] = float(item.text()) if item else 0.0
                except ValueError:
                    arr[i, j] = 0.0
        return arr

    def _write_matrix(self, table: QTableWidget, matrix: np.ndarray):
        m, n = matrix.shape
        table.setRowCount(m)
        table.setColumnCount(n)
        for i in range(m):
            for j in range(n):
                self._set_cell(table, i, j, f"{matrix[i, j]:g}")

    def _read_row_labels(self, expected: int) -> List[str]:
        raw = [s.strip() for s in self.edit_row_labels.text().split(",") if s.strip()]
        while len(raw) < expected:
            raw.append(f"R{len(raw)+1}")
        return raw[:expected]

    def _read_col_labels(self, expected: int) -> List[str]:
        raw = [s.strip() for s in self.edit_col_labels.text().split(",") if s.strip()]
        while len(raw) < expected:
            raw.append(f"C{len(raw)+1}")
        return raw[:expected]

    def _write_row_labels(self, labels: List[str]):
        self.edit_row_labels.setText(", ".join(labels))

    def _write_col_labels(self, labels: List[str]):
        self.edit_col_labels.setText(", ".join(labels))

    def _update_size_combo(self, m: int, n: int):
        """Set the combo box to match the current matrix size."""
        mapping = {(2, 2): 0, (3, 3): 1, (4, 4): 2}
        idx = mapping.get((m, n), 3)
        self.combo_size.blockSignals(True)
        self.combo_size.setCurrentIndex(idx)
        self.combo_size.blockSignals(False)
        if idx == 3:
            self.spin_rows.setVisible(True)
            self.spin_cols.setVisible(True)
        else:
            self.spin_rows.setVisible(False)
            self.spin_cols.setVisible(False)
