"""
tests/test_solver.py

Tests for AI Solver Mode's core logic: it must always return a real
A*-discovered path (matching what test_astar.py already proved is
optimal), work from arbitrary states, and correctly recognize an
already-completed state.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE, GameState
from game.puzzles import build_registry, is_goal
from ai.solver import get_solver_path


def test_solver_path_from_initial_state_matches_known_optimal():
    registry = build_registry()
    path = get_solver_path(INITIAL_STATE, registry)

    assert path is not None
    assert len(path) == 8
    assert path[0].id == "inspect_painting"


def test_solver_path_replays_correctly_to_goal():
    registry = build_registry()
    path = get_solver_path(INITIAL_STATE, registry)

    state = INITIAL_STATE
    for action in path:
        assert action.preconditions(state)
        state = action.effects(state)
    assert is_goal(state)


def test_solver_path_is_empty_when_already_at_goal():
    registry = build_registry()
    path = get_solver_path(INITIAL_STATE, registry)

    state = INITIAL_STATE
    for action in path:
        state = action.effects(state)
    assert is_goal(state)

    result = get_solver_path(state, registry)
    assert result == []


def test_solver_path_from_arbitrary_intermediate_state():
    """Proves Solver Mode works mid-game, not just from the very start -
    this is what makes the live viva demo of state-dependent
    optimality possible.
    """
    registry = build_registry()
    s_painting = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset({"portrait_year", "safe_code"}),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset({"safe"}),
        known_facts=frozenset({("portrait_year", "1888"), ("safe_code", "1888")}),
    )
    path = get_solver_path(s_painting, registry)

    assert path[0].id == "enter_safe_code"
    assert len(path) == 6