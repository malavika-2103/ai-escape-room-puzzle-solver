"""
ai/solver.py

AI Solver Mode's core logic (PRD Section 22): given the CURRENT
GameState, run A* and return the resulting action path. This is
consumed by the Pygame UI (main.py) to animate the solution one
action at a time - it must NEVER be a hardcoded sequence, only ever
the real output of a fresh A* search (PRD Section 22.3).

Zero dependency on Pygame - fully testable on its own.
"""

from typing import List, Optional

from game.state import GameState
from game.actions import Action, ActionRegistry
from game.puzzles import is_goal
from ai.astar import AStarSearch
from ai.heuristic import calculate_heuristic


def get_solver_path(
    state: GameState,
    registry: ActionRegistry,
    heuristic=calculate_heuristic,
) -> Optional[List[Action]]:
    """Run A* from `state` and return the optimal action path.

    Returns an empty list if `state` is already a goal state (nothing
    left to solve), or None if `state` is unsolvable.
    """
    if is_goal(state):
        return []

    search = AStarSearch(state, is_goal, registry, heuristic)
    result = search.search()
    if result is None:
        return None

    path, _cost = result
    return path