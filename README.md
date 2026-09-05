# AI Escape Room Puzzle Solver

B.Tech AI course project (AD500A). See `PRD_v4.0` for the full specification.

## Status

This is the **project skeleton only**. No game logic, AI, or UI has been
implemented yet — every `.py` file under `src/` contains just a docstring
describing what will eventually go there. This matches Step 1 of the
build plan: get the structure right before writing any real code.

## Folder structure

```
ai_escape_room/
├── src/
│   ├── main.py          # Entry point (will launch Pygame later)
│   ├── game/             # GameState, Actions, puzzles, engine
│   ├── ai/               # A*, UCS, heuristic, solver, counterfactual
│   ├── analysis/         # Player logging, metrics, comparison
│   └── ui/                # Pygame screens
├── tests/                 # One test file per subsystem
├── assets/                # Sprites, backgrounds, audio (empty for now)
├── data/
│   └── room_config.json  # Optional non-code config data
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup (do this next, in your own terminal)

1. Open this folder in VS Code (`File > Open Folder...`).
2. Open a terminal inside VS Code (`Terminal > New Terminal`).
3. Create a virtual environment:
   ```
   python3 -m venv venv
   ```
4. Activate it:
   - Mac/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`
5. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
6. Verify everything is wired up:
   ```
   python src/main.py
   ```
   You should see: `AI Escape Room Puzzle Solver - project skeleton is set up correctly.`
7. Verify pytest works:
   ```
   pytest
   ```
   You should see 7 tests pass (one placeholder per test file).

## Next step

Once the above all works, we implement `GameState` in `src/game/state.py`
(PRD Section 10) with real tests in `tests/test_state.py`.
