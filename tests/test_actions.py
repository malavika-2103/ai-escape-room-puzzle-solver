"""
tests/test_actions.py

Tests for the Action model and ActionRegistry, using two small
example actions (not the real puzzle actions yet - those come
in Step 5). This proves the mechanism works before we build the
full puzzle graph on top of it.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from game.state import GameState
from game.actions import Action, ActionRegistry, get_successors


def make_empty_state(location="study", inventory=None):
    return GameState(
        location=location,
        inventory=frozenset(inventory or []),
        discovered_clues=frozenset(),
        solved_puzzles=frozenset(),
        unlocked_objects=frozenset(),
        known_facts=frozenset(),
    )


# --- Two simple example actions, used only for testing the mechanism ---

def _pickup_precondition(state: GameState) -> bool:
    return "brass_key" not in state.inventory


def _pickup_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory | {"brass_key"},
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects,
        known_facts=state.known_facts,
    )


def make_pickup_action():
    return Action(
        id="pickup_brass_key",
        name="Pick up brass key",
        description="Pick up the brass key from the desk.",
        preconditions=_pickup_precondition,
        effects=_pickup_effect,
        cost=1,
        category="acquisition",
    )


def make_mistake_action():
    """An example excluded-from-search action, per PRD 11.3."""
    return Action(
        id="try_wrong_code",
        name="Try wrong code",
        description="Enter a known-incorrect safe code.",
        preconditions=lambda state: True,
        effects=lambda state: state,  # no real effect
        cost=3,
        category="mistake",
        searchable=False,
    )


def test_action_creation():
    action = make_pickup_action()
    assert action.id == "pickup_brass_key"
    assert action.cost == 1
    assert action.category == "acquisition"
    assert action.searchable is True


def test_registry_register_and_lookup():
    registry = ActionRegistry()
    action = make_pickup_action()
    registry.register(action)

    assert registry.get_action_by_id("pickup_brass_key") is action
    assert action in registry.get_all_actions()


def test_registry_rejects_duplicate_ids():
    registry = ActionRegistry()
    registry.register(make_pickup_action())
    with pytest.raises(ValueError):
        registry.register(make_pickup_action())


def test_get_action_by_id_missing_raises():
    registry = ActionRegistry()
    with pytest.raises(KeyError):
        registry.get_action_by_id("does_not_exist")


def test_searchable_actions_excludes_mistakes():
    registry = ActionRegistry()
    registry.register(make_pickup_action())
    registry.register(make_mistake_action())

    searchable = registry.get_searchable_actions()
    searchable_ids = [a.id for a in searchable]

    assert "pickup_brass_key" in searchable_ids
    assert "try_wrong_code" not in searchable_ids
    # But it should still exist if you ask for ALL actions:
    all_ids = [a.id for a in registry.get_all_actions()]
    assert "try_wrong_code" in all_ids


def test_precondition_blocks_action_when_already_done():
    """Once brass_key is in inventory, the pickup precondition should fail."""
    action = make_pickup_action()
    state_without_key = make_empty_state()
    state_with_key = make_empty_state(inventory=["brass_key"])

    assert action.preconditions(state_without_key) is True
    assert action.preconditions(state_with_key) is False


def test_effect_produces_correct_successor_state():
    action = make_pickup_action()
    state = make_empty_state()
    next_state = action.effects(state)

    assert "brass_key" in next_state.inventory
    assert "brass_key" not in state.inventory  # original untouched


def test_get_successors_returns_valid_transitions():
    registry = ActionRegistry()
    registry.register(make_pickup_action())

    state = make_empty_state()
    successors = get_successors(state, registry)

    assert len(successors) == 1
    next_state, action = successors[0]
    assert action.id == "pickup_brass_key"
    assert "brass_key" in next_state.inventory


def test_get_successors_excludes_actions_with_failed_preconditions():
    registry = ActionRegistry()
    registry.register(make_pickup_action())

    # Already has the key, so precondition should block it.
    state = make_empty_state(inventory=["brass_key"])
    successors = get_successors(state, registry)

    assert len(successors) == 0


def test_get_successors_excludes_non_searchable_actions():
    registry = ActionRegistry()
    registry.register(make_mistake_action())

    state = make_empty_state()
    successors = get_successors(state, registry)

    # The mistake action is excluded from AI search entirely.
    assert len(successors) == 0