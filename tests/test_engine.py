"""
tests/test_engine.py

Tests for GameEngine - the shared gateway both a future UI and AI
Solver Mode will use to apply actions. Confirms it correctly wraps
ActionRegistry + PlayerSession without introducing any new transition
logic of its own.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from game.state import INITIAL_STATE
from game.puzzles import build_registry, is_goal
from game.engine import GameEngine


def test_engine_starts_at_given_start_state():
    registry = build_registry()
    engine = GameEngine(registry, INITIAL_STATE)
    assert engine.current_state == INITIAL_STATE


def test_get_available_actions_returns_three_opening_branches():
    registry = build_registry()
    engine = GameEngine(registry)

    available_ids = {a.id for a in engine.get_available_actions()}
    assert available_ids == {"inspect_clock", "inspect_painting", "search_bookshelf"}


def test_attempt_valid_action_updates_state_and_logs_success():
    registry = build_registry()
    engine = GameEngine(registry)

    log = engine.attempt_action("inspect_clock")

    assert log.is_valid is True
    assert log.cost == 1
    assert engine.current_state.get_fact("clock_time") == "3:45"


def test_attempt_invalid_action_leaves_state_unchanged():
    """enter_safe_code is not valid at INITIAL_STATE (no code known)."""
    registry = build_registry()
    engine = GameEngine(registry)
    state_before = engine.current_state

    log = engine.attempt_action("enter_safe_code")

    assert log.is_valid is False
    assert engine.current_state == state_before


def test_attempt_unknown_action_id_raises_key_error():
    registry = build_registry()
    engine = GameEngine(registry)

    with pytest.raises(KeyError):
        engine.attempt_action("this_action_does_not_exist")


def test_engine_can_play_a_complete_route_to_the_goal():
    """Proves the engine can drive an entire playthrough end to end -
    the same interface a future Pygame UI or AI Solver Mode would use.
    """
    registry = build_registry()
    engine = GameEngine(registry)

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
        log = engine.attempt_action(action_id)
        assert log.is_valid is True

    assert is_goal(engine.current_state)
    assert engine.session.total_cost() == 8


def test_reset_starts_a_fresh_session():
    registry = build_registry()
    engine = GameEngine(registry)
    engine.attempt_action("inspect_clock")
    assert engine.current_state != INITIAL_STATE

    engine.reset()
    assert engine.current_state == INITIAL_STATE
    assert engine.session.total_cost() == 0


def test_engine_available_actions_match_ai_successors():
    """Sanity check that the engine's notion of "what's available" agrees
    with the AI's own get_successors - proving there is really only
    ONE set of rules being consulted, not two.
    """
    from game.actions import get_successors

    registry = build_registry()
    engine = GameEngine(registry)

    engine_ids = {a.id for a in engine.get_available_actions()}
    ai_ids = {action.id for _, action in get_successors(INITIAL_STATE, registry)}

    # Every AI-searchable option must also appear as an engine-available
    # option (the engine's set may be a superset if non-searchable
    # actions exist, but none currently do, so they should match exactly).
    assert ai_ids == engine_ids

def test_engine_tracks_its_own_start_state():
    """PRD 20.1: comparison must use the SAME state the session began
    at, so the engine needs to remember it, not just the current state.
    """
    registry = build_registry()
    engine = GameEngine(registry)
    assert engine.start_state == INITIAL_STATE

    engine.attempt_action("inspect_clock")
    assert engine.start_state == INITIAL_STATE  # unchanged by playing
    assert engine.current_state != INITIAL_STATE  # but current_state moved on

    from game.state import GameState
    custom_state = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset({"clock_time"}),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset(),
        known_facts=frozenset({("clock_time", "3:45")}),
    )
    engine.reset(custom_state)
    assert engine.start_state == custom_state
    assert engine.current_state == custom_state