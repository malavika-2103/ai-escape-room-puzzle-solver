"""
tests/test_astar.py

Tests for A* search correctness: finds a solution, finds the OPTIMAL
(minimum-cost) solution, works from arbitrary valid states, correctly
reports "no solution" when unsolvable, and produces a path that
replays validly from start to goal (PRD Section 25.2).
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE, GameState
from game.actions import ActionRegistry
from game.puzzles import build_registry, is_goal
from ai.astar import AStarSearch
from ai.heuristic import h_zero


def test_astar_finds_a_solution_from_initial_state():
    registry = build_registry()
    search = AStarSearch(INITIAL_STATE, is_goal, registry, h_zero)
    result = search.search()

    assert result is not None
    path, cost = result
    assert len(path) > 0
    assert cost > 0


def test_astar_finds_the_optimal_cost_from_initial_state():
    """The Painting-first route is the cheapest documented route:
    inspect_painting(1) + remove_painting(1) + enter_safe_code(1)
    + inspect_safe(1) + use_brass_key_on_cabinet(1) + inspect_cabinet(1)
    + use_exit_key_on_door(1) + move_to_exit(1) = 8.
    A* must find this exact minimum, not just *a* solution.
    """
    registry = build_registry()
    search = AStarSearch(INITIAL_STATE, is_goal, registry, h_zero)
    path, cost = search.search()

    assert cost == 8


def test_astar_path_replays_correctly_to_goal():
    """PRD 25.2: every returned path must be replayable, ending at the
    goal, with the summed action costs matching the reported cost.
    """
    registry = build_registry()
    search = AStarSearch(INITIAL_STATE, is_goal, registry, h_zero)
    path, reported_cost = search.search()

    state = INITIAL_STATE
    total_cost = 0
    for action in path:
        assert action.preconditions(state)
        state = action.effects(state)
        total_cost += action.cost

    assert is_goal(state)
    assert total_cost == reported_cost


def test_astar_works_from_arbitrary_valid_state():
    """PRD Section 12.5 / 17.2: A* must work from a state other than
    the initial one. Using S_painting: portrait_year known, safe_code
    known, safe revealed - the optimal continuation should begin with
    enter_safe_code directly (no need to solve the clock).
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

    search = AStarSearch(s_painting, is_goal, registry, h_zero)
    path, cost = search.search()

    assert path[0].id == "enter_safe_code"
    assert cost == 6


def test_astar_state_dependent_optimality_demonstration():
    """PRD Section 17: two different valid states must produce two
    DIFFERENT optimal continuations, proving optimality depends on
    the state, not just "being somewhere in the room."

    Note: from S_clock, A* actually abandons the clock branch in favor
    of painting, because finishing the clock branch (solve_clock_puzzle
    cost 2 + inspect_clock_compartment cost 1 = 3) costs more than
    starting the painting branch fresh (inspect_painting cost 1 +
    remove_painting cost 1 = 2) - even though clock_time is already
    known. A* optimizes purely on remaining cost, never on sunk cost.
    This is itself a valid demonstration of state-dependent optimality:
    the two states clearly produce different optimal first actions.
    """
    registry = build_registry()

    s_clock = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset({"clock_time"}),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset(),
        known_facts=frozenset({("clock_time", "3:45")}),
    )
    s_painting = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset({"portrait_year", "safe_code"}),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset({"safe"}),
        known_facts=frozenset({("portrait_year", "1888"), ("safe_code", "1888")}),
    )

    path_from_clock, cost_from_clock = AStarSearch(
        s_clock, is_goal, registry, h_zero
    ).search()
    path_from_painting, cost_from_painting = AStarSearch(
        s_painting, is_goal, registry, h_zero
    ).search()

    # The two states produce genuinely different optimal first actions.
    assert path_from_clock[0].id != path_from_painting[0].id
    assert path_from_painting[0].id == "enter_safe_code"

    # And different total remaining costs, since S_painting is already
    # further along toward the goal than S_clock.
    assert cost_from_painting == 6
    assert cost_from_clock == 8


def test_astar_returns_none_when_unsolvable():
    """An empty action registry means no actions exist at all, so a
    non-goal start state must be correctly reported as unsolvable.
    """
    empty_registry = ActionRegistry()
    search = AStarSearch(INITIAL_STATE, is_goal, empty_registry, h_zero)
    result = search.search()

    assert result is None


def test_astar_stats_are_recorded():
    registry = build_registry()
    search = AStarSearch(INITIAL_STATE, is_goal, registry, h_zero)
    search.search()
    stats = search.get_stats()

    assert stats["nodes_expanded"] > 0
    assert stats["nodes_generated"] > 0
    assert stats["max_frontier_size"] > 0
    assert stats["search_time_ms"] >= 0