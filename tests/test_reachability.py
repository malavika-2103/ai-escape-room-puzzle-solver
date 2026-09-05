"""
Tests for reachability validation and solution enumeration
(PRD Section 25.3-25.4, and PRD Must-Have #111: at least three
complete solution paths).
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE
from game.puzzles import build_registry, is_goal
from ai.reachability import (
    compute_reachable_states,
    enumerate_solutions,
    validate_reachability,
)


def test_goal_is_reachable_from_initial_state():
    registry = build_registry()
    report = validate_reachability(INITIAL_STATE, is_goal, registry)
    assert report["goal_reachable"] is True


def test_opening_branch_count_matches_prd_target():
    """PRD Section 12.6 design target: 3 opening branches (clock,
    painting, bookshelf) available from the initial state.
    """
    registry = build_registry()
    report = validate_reachability(INITIAL_STATE, is_goal, registry)
    assert report["opening_branch_count"] == 3


def test_unique_reachable_states_is_reported_and_positive():
    registry = build_registry()
    states = compute_reachable_states(INITIAL_STATE, registry)
    print(f"Unique reachable states: {len(states)}")
    assert len(states) > 0


def test_at_least_three_distinct_solution_paths_exist():
    """PRD Must-Have #111 / Section 25.4."""
    registry = build_registry()
    solutions = enumerate_solutions(INITIAL_STATE, is_goal, registry, max_solutions=20)
    assert len(solutions) >= 3


def test_enumerated_solutions_are_genuinely_distinct():
    """Guards against the enumerator accidentally returning the same
    sequence more than once.
    """
    registry = build_registry()
    solutions = enumerate_solutions(INITIAL_STATE, is_goal, registry, max_solutions=20)
    assert len(solutions) == len(set(solutions))


def test_max_solutions_bound_is_respected():
    registry = build_registry()
    solutions = enumerate_solutions(INITIAL_STATE, is_goal, registry, max_solutions=2)
    assert len(solutions) <= 2


def test_all_enumerated_solutions_replay_validly_to_goal():
    """PRD Section 25.2: every path the enumerator finds must actually
    be a legal, replayable sequence of actions ending at the goal.
    """
    registry = build_registry()
    solutions = enumerate_solutions(INITIAL_STATE, is_goal, registry, max_solutions=20)

    for action_ids in solutions:
        state = INITIAL_STATE
        for action_id in action_ids:
            action = registry.get_action_by_id(action_id)
            assert action.preconditions(state)
            state = action.effects(state)
        assert is_goal(state)


def test_reachability_report_prints_experiment_6_summary():
    """PRD Section 26.6 (Experiment 6: State-Space Size) - prints the
    exact fields the report requires, from real executed code.
    """
    registry = build_registry()
    report = validate_reachability(INITIAL_STATE, is_goal, registry, max_solutions=20)

    print(f"Reachable states: {report['unique_reachable_states']}")
    print(f"Searchable actions: {len(registry.get_searchable_actions())}")
    print(f"Goal reachable: {report['goal_reachable']}")
    print(
        "Distinct complete solution paths found "
        f"(up to enumeration limit): {len(report['distinct_solution_paths'])}"
    )

    assert report["goal_reachable"] is True
    assert len(report["distinct_solution_paths"]) >= 3