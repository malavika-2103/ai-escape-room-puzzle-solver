"""
Tests for player action logging (PRD Section 19).
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE
from game.actions import Action
from game.puzzles import build_registry
from analysis.logger import PlayerSession


def test_valid_action_is_logged_with_correct_cost_and_progress():
    registry = build_registry()
    action = registry.get_action_by_id("inspect_painting")

    session = PlayerSession(INITIAL_STATE)
    log = session.log_action(action)

    assert log.is_valid is True
    assert log.cost == action.cost
    assert log.state_after != log.state_before
    assert log.is_advanced is True
    assert log.is_mistake is False
    assert log.is_revisit is False


def test_invalid_action_attempt_leaves_state_unchanged():
    """enter_safe_code's precondition fails at INITIAL_STATE, since
    safe_code isn't known yet (PRD Section 19.6).
    """
    registry = build_registry()
    action = registry.get_action_by_id("enter_safe_code")

    session = PlayerSession(INITIAL_STATE)
    log = session.log_action(action)

    assert log.is_valid is False
    assert log.cost == 0
    assert log.state_after == log.state_before
    assert session.current_state == INITIAL_STATE


def test_mistake_category_is_flagged_regardless_of_effect():
    """A synthetic mistake action, since no bundled mistake action is
    guaranteed to exist in the puzzle registry yet.
    """
    mistake_action = Action(
        id="try_wrong_code",
        name="Try a wrong code",
        description="Enter an incorrect code into the safe.",
        preconditions=lambda state: True,
        effects=lambda state: state,  # no actual state change
        cost=3,
        category="mistake",
        searchable=False,
    )

    session = PlayerSession(INITIAL_STATE)
    log = session.log_action(mistake_action)

    assert log.is_mistake is True
    assert log.is_advanced is False  # a mistake is never progress


def test_revisit_is_detected_when_state_does_not_change():
    """A synthetic 'reinspect' action - already-known information,
    so the resulting state is one we've already visited.
    """
    reinspect_action = Action(
        id="reinspect_clock",
        name="Reinspect the clock",
        description="Look at the clock again, already known.",
        preconditions=lambda state: True,
        effects=lambda state: state,
        cost=2,
        category="wasteful",
        searchable=False,
    )

    session = PlayerSession(INITIAL_STATE)
    log = session.log_action(reinspect_action)

    assert log.is_revisit is True


def test_effect_tags_are_derived_from_category():
    registry = build_registry()
    action = registry.get_action_by_id("inspect_painting")

    session = PlayerSession(INITIAL_STATE)
    log = session.log_action(action)

    assert log.category == action.category
    assert log.effect_tags == (
        ("discovery",) if action.category == "discovery" else log.effect_tags
    )
    # Whatever the real category turns out to be, the tag must come
    # from the shared mapping, not be invented per-action.
    from analysis.logger import CATEGORY_TO_EFFECT_TAGS
    assert log.effect_tags == CATEGORY_TO_EFFECT_TAGS.get(action.category, ())


def test_session_tracks_running_totals_across_multiple_actions():
    registry = build_registry()

    session = PlayerSession(INITIAL_STATE)
    session.log_action(registry.get_action_by_id("inspect_painting"))
    session.log_action(registry.get_action_by_id("remove_painting"))

    mistake_action = Action(
        id="try_wrong_code",
        name="Try a wrong code",
        description="Enter an incorrect code into the safe.",
        preconditions=lambda state: True,
        effects=lambda state: state,
        cost=3,
        category="mistake",
        searchable=False,
    )
    session.log_action(mistake_action)

    assert session.total_cost() == (
        registry.get_action_by_id("inspect_painting").cost
        + registry.get_action_by_id("remove_painting").cost
        + 3
    )
    assert session.mistake_count() == 1
    assert len(session.logs) == 3