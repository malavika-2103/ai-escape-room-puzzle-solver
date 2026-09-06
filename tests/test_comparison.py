"""
tests/test_comparison.py

Tests for player-vs-AI comparison (PRD Sections 20-21): efficiency,
cost gap, action gap, and correct handling of incomplete runs.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE
from game.puzzles import build_registry
from analysis.logger import PlayerSession
from analysis.comparison import compare_player_to_ai


def play_optimal_route(session, registry):
    """Replay the cheapest documented route (Painting-first, cost 8)
    through a PlayerSession, action by action.
    """
    route = [
        "inspect_painting",
        "remove_painting",
        "enter_safe_code",
        "inspect_safe",
        "use_brass_key_on_cabinet",
        "inspect_cabinet",
        "use_exit_key_on_door",
        "move_to_exit",
    ]
    for action_id in route:
        action = registry.get_action_by_id(action_id)
        session.log_action(action)
    return session


def test_player_matching_optimal_route_gets_100_percent_efficiency():
    registry = build_registry()
    session = PlayerSession(INITIAL_STATE)
    play_optimal_route(session, registry)

    report = compare_player_to_ai(session, INITIAL_STATE, registry)

    assert report.player_completed is True
    assert report.player_cost == 8
    assert report.ai_optimal_cost == 8
    assert report.efficiency_percent == 100.0
    assert report.cost_gap == 0
    assert report.action_gap == 0


def test_less_efficient_player_route_reports_correct_gaps():
    """Clock-first route costs 12 total (1+2+1+1+1+1+1+1+1... let's
    just trust the puzzle tests: it's more expensive than 8), so
    efficiency should be below 100% with positive gaps.
    """
    registry = build_registry()
    session = PlayerSession(INITIAL_STATE)

    route = [
        "inspect_clock",
        "solve_clock_puzzle",
        "inspect_clock_compartment",
        "enter_safe_code",
        "inspect_safe",
        "use_brass_key_on_cabinet",
        "inspect_cabinet",
        "use_exit_key_on_door",
        "move_to_exit",
    ]
    for action_id in route:
        action = registry.get_action_by_id(action_id)
        session.log_action(action)

    report = compare_player_to_ai(session, INITIAL_STATE, registry)

    assert report.player_completed is True
    assert report.ai_optimal_cost == 8
    assert report.player_cost > report.ai_optimal_cost
    assert report.efficiency_percent < 100.0
    assert report.cost_gap == report.player_cost - report.ai_optimal_cost
    assert report.action_gap == report.player_action_count - report.ai_action_count


def test_incomplete_run_does_not_report_efficiency():
    registry = build_registry()
    session = PlayerSession(INITIAL_STATE)

    # Only do the first action - never reach the goal.
    action = registry.get_action_by_id("inspect_clock")
    session.log_action(action)

    report = compare_player_to_ai(session, INITIAL_STATE, registry)

    assert report.player_completed is False
    assert report.efficiency_percent is None
    assert report.cost_gap is None
    assert report.action_gap is None
    # AI's numbers should still be reported, even if the player isn't done.
    assert report.ai_optimal_cost is not None


def test_comparison_uses_the_given_start_state_not_always_initial():
    """PRD 20.1: the reference solution must come from the SAME state
    the player's session actually began at.
    """
    registry = build_registry()
    from game.state import GameState

    s_painting = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset({"portrait_year", "safe_code"}),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset({"safe"}),
        known_facts=frozenset({("portrait_year", "1888"), ("safe_code", "1888")}),
    )
    session = PlayerSession(s_painting)

    remaining_route = [
        "enter_safe_code",
        "inspect_safe",
        "use_brass_key_on_cabinet",
        "inspect_cabinet",
        "use_exit_key_on_door",
        "move_to_exit",
    ]
    for action_id in remaining_route:
        action = registry.get_action_by_id(action_id)
        session.log_action(action)

    report = compare_player_to_ai(session, s_painting, registry)

    # From S_painting, optimal cost is 6 (established in test_astar.py),
    # NOT 8 (which would be the cost from INITIAL_STATE).
    assert report.ai_optimal_cost == 6
    assert report.efficiency_percent == 100.0


def test_report_can_be_printed_without_error(capsys):
    registry = build_registry()
    session = PlayerSession(INITIAL_STATE)
    play_optimal_route(session, registry)
    report = compare_player_to_ai(session, INITIAL_STATE, registry)

    from analysis.comparison import print_comparison_report
    print_comparison_report(report)

    captured = capsys.readouterr()
    assert "Efficiency:" in captured.out
    assert "100.0%" in captured.out