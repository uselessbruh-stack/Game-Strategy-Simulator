# 🎮 Game Strategy Simulator

A **professional PyQt5 desktop application** for building, analyzing, and visualizing game-theory strategic interactions. Compute Nash Equilibria (pure & mixed), view interactive payoff heatmaps, and export publication-ready results.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![PyQt5](https://img.shields.io/badge/PyQt5-Desktop_App-green)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Last Commit](https://img.shields.io/github/last-commit/uselessbruh-stack/Game-Strategy-Simulator?style=flat-square)

---

## ✨ Features

- 🖥️ **Professional Desktop GUI** – Built with PyQt5, featuring a sleek dark theme
- 🧮 **Nash Equilibrium Solver** – Computes both pure-strategy and mixed-strategy equilibria via [nashpy](https://github.com/drvinceknight/nashpy)
- 🔥 **Interactive Heatmaps** – Dual side-by-side payoff heatmaps with equilibrium overlays (star markers & highlighted borders)
- 📚 **Built-in Presets** – Classic games: Prisoner's Dilemma, Battle of the Sexes, Coordination Game, Stag Hunt, Matching Pennies, Hawk-Dove
- 📊 **Game Analysis** – Dominant strategy detection, symmetry checks, zero-sum identification, payoff range statistics
- 💾 **Save & Load** – Persist games as `.game` JSON files with recent-games tracking
- 📤 **Export** – Export results as CSV, PNG heatmaps, or formatted PDF reports
- ⌨️ **Keyboard Shortcuts** – Ctrl+N, Ctrl+O, Ctrl+S, and more for power users
- 🎨 **Dark Theme** – Professional QSS stylesheet with accent highlights

---

## 📂 Project Structure

```
Game-Strategy-Simulator/
├── main.py                       # PyQt5 app entry point
├── requirements.txt              # Python dependencies
├── core/
│   ├── game_models.py            # Game, Equilibrium, GameStats dataclasses
│   └── game_calculator.py        # Nash equilibrium solver & game analysis
├── ui/
│   ├── main_window.py            # Main application window (menus, toolbar, layout)
│   ├── game_editor.py            # Matrix editor, presets, size selector
│   ├── visualization.py          # Embedded matplotlib heatmap canvas
│   └── results_panel.py          # Equilibria & statistics display
├── utils/
│   ├── presets.py                # Built-in game presets
│   └── export.py                 # CSV / PNG / PDF export
└── assets/
    └── styles/
        └── dark_theme.qss        # Dark theme stylesheet
```

---

## 🚀 Getting Started

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/uselessbruh-stack/Game-Strategy-Simulator.git
cd Game-Strategy-Simulator
```

### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 3️⃣ Launch the Application
```bash
python main.py
```

---

## 🔧 Usage

### Loading a Preset Game
1. Select a game from the **Preset Games** dropdown (e.g., "Prisoner's Dilemma")
2. The payoff matrices and strategy labels auto-populate
3. Click **⚡ Calculate Nash Equilibria**

### Custom Game
1. Choose a matrix size from **Game Size** (2×2, 3×3, 4×4, or custom up to 10×10)
2. Enter payoff values in the **Player 1** and **Player 2** tables
3. Edit strategy names in the **Strategy Labels** fields
4. Click **⚡ Calculate Nash Equilibria**

### Viewing Results
- **Heatmaps** – Dual color-coded payoff visualizations with equilibrium markers
- **Results Panel** – Pure/mixed equilibria details, game statistics, and recommendations
- **Zoom/Pan** – Use the matplotlib toolbar to explore heatmaps

### Saving & Exporting
| Action | Shortcut | Description |
|---|---|---|
| New Game | `Ctrl+N` | Clear editor and start fresh |
| Open | `Ctrl+O` | Load a saved `.game` file |
| Save | `Ctrl+S` | Save current game to `.game` JSON |
| Save As | `Ctrl+Shift+S` | Save to a new file |
| Export CSV | File → Export | Payoff matrices + equilibria as CSV |
| Export PNG | File → Export | Heatmap visualization as image |
| Export PDF | File → Export | Full report with heatmap + analysis |

---

## 📊 Built-in Game Presets

| Game | Type | Key Insight |
|---|---|---|
| Prisoner's Dilemma | 2×2 | Dominant strategy leads to suboptimal outcome |
| Battle of the Sexes | 2×2 | Multiple equilibria requiring coordination |
| Coordination Game | 2×2 | Aligned incentives with multiple equilibria |
| Stag Hunt | 2×2 | Risk-dominant vs payoff-dominant equilibria |
| Matching Pennies | 2×2 | Pure zero-sum game with mixed equilibrium |
| Hawk-Dove | 2×2 | Conflict model with asymmetric equilibria |

---

## ⚙️ Requirements

- Python **3.9+**
- Dependencies listed in [`requirements.txt`](requirements.txt)

### Core Dependencies
| Package | Purpose |
|---|---|
| PyQt5 | Desktop GUI framework |
| numpy | Matrix operations |
| matplotlib | Heatmap visualization |
| seaborn | Statistical colormaps |
| nashpy | Nash equilibrium computation |
| pandas | Data handling for export |

---

## 📜 License

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions are welcome!
- Fork the repo
- Create a feature branch (`git checkout -b feature-name`)
- Commit changes & open a PR

---

## 🙌 Acknowledgements

- [nashpy](https://github.com/drvinceknight/nashpy) for Nash Equilibria computation
- [PyQt5](https://riverbankcomputing.com/software/pyqt/) for the desktop GUI framework
- Game theory fundamentals from **John Nash** and classic strategic interaction models
