"""
ai/solver.py

AI Solver Mode's core logic (PRD Section 22), plus Debug/Professor
Mode's search-report logic (PRD Section 30). Both are pure functions
over GameState/ActionRegistry - zero dependency on Pygame, fully
testable on their own.
"""

from typing import Any, Dict, List, Optional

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

    Returns an empty list if `state` is already a goal state, or None
    if `state` is unsolvable.
    """
    if is_goal(state):
        return []

    search = AStarSearch(state, is_goal, registry, heuristic)
    result = search.search()
    if result is None:
        return None

    path, _cost = result
    return path


def run_search_and_report(
    state: GameState,
    registry: ActionRegistry,
    heuristic=calculate_heuristic,
) -> Dict[str, Any]:
    """Run a fresh A* search from `state` and package everything
    Debug/Professor Mode needs to display (PRD Section 30.2) into a
    single dictionary. Always runs a REAL search - nothing here is
    estimated or fabricated.
    """
    h_start = heuristic(state)

    if is_goal(state):
        return {
            "solvable": True,
            "already_at_goal": True,
            "solution_length": 0,
            "solution_cost": 0,
            "h_start": h_start,
            "f_start": h_start,
            "nodes_generated": 0,
            "nodes_expanded": 0,
            "open_set_size": 0,
            "closed_set_size": 0,
            "max_frontier_size": 0,
            "search_time_ms": 0.0,
        }

    search = AStarSearch(state, is_goal, registry, heuristic)
    result = search.search()
    stats = search.get_stats()

    if result is None:
        return {
            "solvable": False,
            "already_at_goal": False,
            "solution_length": None,
            "solution_cost": None,
            "h_start": h_start,
            "f_start": h_start,
            **stats,
        }

    path, cost = result
    return {
        "solvable": True,
        "already_at_goal": False,
        "solution_length": len(path),
        "solution_cost": cost,
        "h_start": h_start,
        "f_start": h_start,
        **stats,
    }