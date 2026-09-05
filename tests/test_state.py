"""
tests/test_state.py

Tests for GameState: creation, immutability, hashability, equality,
and fact storage. These are the first "real" tests in the project.
"""

import sys
import os

# Allow "from game.state import ..." to work when running pytest
# from the project root.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from game.state import GameState, INITIAL_STATE


def test_create_gamestate():
    """A GameState can be created with all required fields."""
    state = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset(),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset(),
        known_facts=frozenset(),
    )
    assert state.location == "study"
    assert state.inventory == frozenset()


def test_initial_state_matches_prd():
    """INITIAL_STATE should match the PRD's Appendix A definition."""
    assert INITIAL_STATE.location == "study"
    assert INITIAL_STATE.inventory == frozenset()
    assert INITIAL_STATE.discovered_clues == frozenset()
    assert INITIAL_STATE.solved_puzzles == frozenset()
    assert INITIAL_STATE.unlocked_objects == frozenset()
    assert INITIAL_STATE.known_facts == frozenset()


def test_gamestate_is_immutable():
    """Trying to change a field after creation must raise an error."""
    state = INITIAL_STATE
    with pytest.raises(Exception):
        state.location = "exit"  # should be rejected


def test_gamestate_is_hashable():
    """GameState must work as a dictionary key / set member.

    A* relies on this to track visited states efficiently.
    """
    state_a = INITIAL_STATE
    state_b = GameState(
        location="study",
        inventory=frozenset(),
        discovered_clues=frozenset(),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset(),
        known_facts=frozenset(),
    )
    visited = {state_a}
    assert state_b in visited  # equal states should hash the same


def test_equivalent_states_are_equal():
    """Two separately created states with identical content are equal."""
    state_a = GameState(
        location="study",
        inventory=frozenset({"brass_key"}),
        discovered_clues=frozenset(),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset(),
        known_facts=frozenset(),
    )
    state_b = GameState(
        location="study",
        inventory=frozenset({"brass_key"}),
        discovered_clues=frozenset(),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset(),
        known_facts=frozenset(),
    )
    assert state_a == state_b
    assert state_a is not state_b  # different objects, same value


def test_get_fact_returns_none_when_missing():
    """get_fact should return None for a fact that hasn't been discovered."""
    assert INITIAL_STATE.get_fact("safe_code") is None


def test_with_fact_adds_a_new_fact():
    """with_fact should return a NEW state containing the fact."""
    new_state = INITIAL_STATE.with_fact("clock_time", "3:45")
    assert new_state.get_fact("clock_time") == "3:45"


def test_with_fact_does_not_mutate_original():
    """The original state must be untouched (proves immutability in practice)."""
    original = INITIAL_STATE
    new_state = original.with_fact("clock_time", "3:45")
    assert original.get_fact("clock_time") is None
    assert new_state.get_fact("clock_time") == "3:45"


def test_with_fact_replaces_existing_value_for_same_key():
    """Each fact key should have at most one active value (PRD 10.3)."""
    state = INITIAL_STATE.with_fact("safe_code", "0000")
    corrected_state = state.with_fact("safe_code", "1888")
    assert corrected_state.get_fact("safe_code") == "1888"
    # Only one entry for "safe_code" should exist in known_facts.
    safe_code_entries = [
        (k, v) for k, v in corrected_state.known_facts if k == "safe_code"
    ]
    assert len(safe_code_entries) == 1