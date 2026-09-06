"""
tests/test_room_view.py

Tests for the pure logic in ui/room_view.py: locked vs. available vs.
complete status detection. Does not touch pygame's display, so no
pygame.init() is needed - these are plain functions over GameState.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE, GameState
from game.puzzles import build_registry
from ui.room_view import is_object_locked, get_object_status


def test_safe_cabinet_exit_are_locked_at_initial_state():
    assert is_object_locked("safe", INITIAL_STATE) is True
    assert is_object_locked("cabinet", INITIAL_STATE) is True
    assert is_object_locked("exit_door", INITIAL_STATE) is True


def test_clock_painting_bookshelf_are_never_locked():
    assert is_object_locked("clock", INITIAL_STATE) is False
    assert is_object_locked("painting", INITIAL_STATE) is False
    assert is_object_locked("bookshelf", INITIAL_STATE) is False


def test_safe_becomes_unlocked_once_revealed():
    state = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset({"portrait_year", "safe_code"}),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset({"safe"}),
        known_facts=frozenset({("portrait_year", "1888"), ("safe_code", "1888")}),
    )
    assert is_object_locked("safe", state) is False


def test_get_object_status_shows_locked_label_at_initial_state():
    registry = build_registry()
    status_text, _color = get_object_status("safe", INITIAL_STATE, registry)
    assert status_text == "(locked)"


def test_get_object_status_shows_action_id_when_available():
    registry = build_registry()
    status_text, _color = get_object_status("clock", INITIAL_STATE, registry)
    assert status_text == "inspect_clock"


def test_get_object_status_shows_complete_after_full_sequence():
    registry = build_registry()
    action = registry.get_action_by_id("inspect_painting")
    state = action.effects(INITIAL_STATE)
    action2 = registry.get_action_by_id("remove_painting")
    state = action2.effects(state)

    status_text, _color = get_object_status("painting", state, registry)
    assert status_text == "(complete)"