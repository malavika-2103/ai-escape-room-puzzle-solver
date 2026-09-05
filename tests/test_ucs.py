"""
Tests for UniformCostSearch (UCS).

These confirm:
    - UCS can solve the environment from the initial state.
    - UCS agrees with A* (using h_zero) on optimal cost — PRD AI-09.
    - UCS works correctly from an arbitrary intermediate state.
    - UCS's returned path replays validly to the goal.
    - UCS returns None when no solution exists.
"""
"""
Tests for UniformCostSearch (UCS).
...
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ai.ucs import UniformCostSearch
from ai.astar import AStarSearch
from ai.heuristic import h_zero
from game.state import INITIAL_STATE
from game.puzzles import build_registry, is_goal
from game.actions import ActionRegistry


def _apply(state, registry, action_id):
    action = registry.get_action_by_id(action_id)
    assert action.preconditions(state), (
        f"Precondition failed for {action_id} — test setup is broken"
    )
    return action.effects(state)


def test_ucs_finds_a_solution_from_initial_state():
    registry = build_registry()
    ucs = UniformCostSearch(INITIAL_STATE, is_goal, registry)
    result = ucs.search()
    assert result is not None
    path, cost = result
    assert len(path) > 0
    assert cost > 0


def test_ucs_matches_astar_optimal_cost_from_initial_state():
    registry = build_registry()

    astar = AStarSearch(INITIAL_STATE, is_goal, registry, h_zero)
    _, astar_cost = astar.search()

    ucs = UniformCostSearch(INITIAL_STATE, is_goal, registry)
    _, ucs_cost = ucs.search()

    assert ucs_cost == astar_cost
    assert ucs_cost == 8  # matches the known optimal cost from Step 6


def test_ucs_works_from_arbitrary_valid_state():
    registry = build_registry()

    # Build S_painting: inspect_painting -> remove_painting
    s_painting = _apply(INITIAL_STATE, registry, "inspect_painting")
    s_painting = _apply(s_painting, registry, "remove_painting")

    ucs = UniformCostSearch(s_painting, is_goal, registry)
    path, cost = ucs.search()

    assert path[0].id == "enter_safe_code"
    assert cost == 6


def test_ucs_path_replays_correctly_to_goal():
    registry = build_registry()
    ucs = UniformCostSearch(INITIAL_STATE, is_goal, registry)
    path, reported_cost = ucs.search()

    state = INITIAL_STATE
    summed_cost = 0
    for action in path:
        assert action.preconditions(state)
        state = action.effects(state)
        summed_cost += action.cost

    assert is_goal(state)
    assert summed_cost == reported_cost


def test_ucs_returns_none_when_unsolvable():
    empty_registry = ActionRegistry()
    ucs = UniformCostSearch(INITIAL_STATE, is_goal, empty_registry)
    result = ucs.search()
    assert result is None