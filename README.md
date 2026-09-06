# AI Escape Room Puzzle Solver

B.Tech AI Course Project (AD500A) — Malavika Raj, S5 AD, UID U2408050, Roll No. 44

A 2D pixel-art-style escape room where classical AI search and planning
operate behind the scenes. The world is a formal, immutable `GameState`;
every meaningful action has explicit preconditions, effects, and a
deterministic cost. A* search (implemented from scratch, no libraries)
finds the minimum-cost solution from the initial state or from any
intermediate state the player has actually reached.

## What this project demonstrates

- Formal state-space representation (`GameState`, immutable, hashable)
- Classical planning-style action schemas (preconditions, effects, costs)
- A* search implemented from scratch, with correct state reopening
- Uniform Cost Search (UCS) as a correctness baseline
- A validated, admissible domain heuristic (tested against UCS across
  37 sampled reachable states — 0 admissibility violations)
- State-dependent optimality: different states produce different
  optimal continuations, proven both by automated tests and live in
  Debug Mode
- Counterfactual decision analysis at the initial branch choice
- Player action logging, independent of GameState
- Player vs AI comparison (efficiency, cost gap, action gap)
- Full reachability analysis: 213 reachable states, 13 searchable
  actions, at least 20 distinct complete solution paths found
- AI Solver Mode: watches the AI solve the room live, from any state
- Debug/Professor Mode: live GameState, applicable actions, and A*
  search statistics (g/h/f, nodes expanded/generated, frontier size)

See `docs/EXPERIMENTS.md` for full experimental results.

## Setup

1. Open this folder in VS Code.
2. Open a terminal (`Terminal > New Terminal`).
3. Create and activate a virtual environment: