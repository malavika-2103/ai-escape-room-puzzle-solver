"""
tests/test_solver.py

Tests for AI Solver Mode's core logic (get_solver_path) and Debug
Mode's search-report logic (run_search_and_report). All results must
come from real A* runs - nothing estimated or hardcoded.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE, GameState
from game.puzzles import build_registry, is_goal
from ai.solver import get_solver_path, run_search_and_report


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


def test_search_report_from_initial_state_has_correct_solution_cost():
    registry = build_registry()
    report = run_search_and_report(INITIAL_STATE, registry)

    assert report["solvable"] is True
    assert report["already_at_goal"] is False
    assert report["solution_cost"] == 8
    assert report["solution_length"] == 8
    assert report["nodes_expanded"] > 0
    assert report["nodes_generated"] > 0
    assert report["search_time_ms"] >= 0


def test_search_report_f_start_equals_h_start_since_g_start_is_zero():
    registry = build_registry()
    report = run_search_and_report(INITIAL_STATE, registry)
    assert report["f_start"] == report["h_start"]


def test_search_report_when_already_at_goal():
    registry = build_registry()
    path = get_solver_path(INITIAL_STATE, registry)
    state = INITIAL_STATE
    for action in path:
        state = action.effects(state)
    assert is_goal(state)

    report = run_search_and_report(state, registry)
    assert report["already_at_goal"] is True
    assert report["solution_cost"] == 0
    assert report["h_start"] == 0


def test_search_report_includes_open_and_closed_set_sizes():
    registry = build_registry()
    report = run_search_and_report(INITIAL_STATE, registry)
    assert "open_set_size" in report
    assert "closed_set_size" in report
    assert report["closed_set_size"] > 0