"""
tests/test_counterfactual.py

Tests for counterfactual analysis (PRD Section 18): evaluating
alternative actions at a decision point by running real A* searches,
never fabricated numbers.

Expected costs below are derived from facts already established and
tested in test_astar.py / test_puzzles.py:
  - Global optimal cost from INITIAL_STATE is 8 (Painting-first route).
  - From a state where only clock_time is known (S_clock, identical to
    the state right after `inspect_clock`), A*'s optimal cost is 8
    (test_astar_state_dependent_optimality_demonstration).
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE
from game.puzzles import build_registry, is_goal
from ai.counterfactual import CounterfactualAnalyzer, analyze_initial_branch_choice
from ai.heuristic import calculate_heuristic


def test_analyzer_evaluates_all_three_opening_branches():
    registry = build_registry()
    analyzer = CounterfactualAnalyzer(registry, is_goal, calculate_heuristic)

    results = analyzer.analyze(INITIAL_STATE, list(registry.get_searchable_actions()))
    action_ids = {r["action"] for r in results}

    # Only the 3 opening actions are valid from INITIAL_STATE - every
    # other registered action's precondition correctly fails here.
    assert action_ids == {"inspect_clock", "inspect_painting", "search_bookshelf"}


def test_total_option_cost_equals_immediate_plus_remaining_for_every_result():
    registry = build_registry()
    analyzer = CounterfactualAnalyzer(registry, is_goal, calculate_heuristic)
    results = analyzer.analyze(INITIAL_STATE, list(registry.get_searchable_actions()))

    for r in results:
        assert r["total_option_cost"] == r["immediate_cost"] + r["remaining_cost"]


def test_painting_branch_has_the_lowest_total_option_cost():
    """This should match A*'s own choice of first action from
    INITIAL_STATE (inspect_painting), and its total_option_cost should
    equal the global optimal cost (8).
    """
    registry = build_registry()
    analyzer = CounterfactualAnalyzer(registry, is_goal, calculate_heuristic)
    results = analyzer.analyze(INITIAL_STATE, list(registry.get_searchable_actions()))

    by_action = {r["action"]: r for r in results}

    assert by_action["inspect_painting"]["total_option_cost"] == 8
    assert by_action["inspect_clock"]["total_option_cost"] == 9
    assert by_action["search_bookshelf"]["total_option_cost"] == 9

    best = min(results, key=lambda r: r["total_option_cost"])
    assert best["action"] == "inspect_painting"


def test_invalid_candidate_actions_are_skipped():
    """enter_safe_code isn't valid at INITIAL_STATE (no code known yet)
    - it must simply be absent from the results, not cause an error.
    """
    registry = build_registry()
    analyzer = CounterfactualAnalyzer(registry, is_goal, calculate_heuristic)

    candidates = [
        registry.get_action_by_id("inspect_clock"),
        registry.get_action_by_id("enter_safe_code"),
    ]
    results = analyzer.analyze(INITIAL_STATE, candidates)

    action_ids = {r["action"] for r in results}
    assert action_ids == {"inspect_clock"}


def test_analyzer_only_evaluates_the_given_candidate_list():
    """PRD 18.3: analysis is scoped to selected candidates, not
    automatically the whole registry.
    """
    registry = build_registry()
    analyzer = CounterfactualAnalyzer(registry, is_goal, calculate_heuristic)

    candidates = [
        registry.get_action_by_id("inspect_clock"),
        registry.get_action_by_id("inspect_painting"),
    ]
    results = analyzer.analyze(INITIAL_STATE, candidates)

    action_ids = {r["action"] for r in results}
    assert action_ids == {"inspect_clock", "inspect_painting"}
    assert "search_bookshelf" not in action_ids


def test_continuation_replays_validly_to_goal():
    """Each returned continuation must be a real, replayable path."""
    registry = build_registry()
    analyzer = CounterfactualAnalyzer(registry, is_goal, calculate_heuristic)
    results = analyzer.analyze(INITIAL_STATE, list(registry.get_searchable_actions()))

    for r in results:
        action = registry.get_action_by_id(r["action"])
        state = action.effects(INITIAL_STATE)
        for step_action in r["continuation"]:
            assert step_action.preconditions(state)
            state = step_action.effects(state)
        assert is_goal(state)


def test_analyze_initial_branch_choice_convenience_function():
    registry = build_registry()
    results = analyze_initial_branch_choice(registry)
    action_ids = {r["action"] for r in results}

    assert action_ids == {"inspect_clock", "inspect_painting", "search_bookshelf"}