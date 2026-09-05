"""
tests/test_puzzles.py

Proves the real puzzle graph is wired correctly by replaying complete
routes from PRD Section 12.4, action by action, and checking:
  1. Every action's precondition holds at the point it's used.
  2. The goal is reached at the end.
  3. Illegal orderings are correctly rejected.
  4. All three opening branches are available from the initial state.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE
from game.actions import get_successors
from game.puzzles import build_registry, is_goal


def play_route(state, registry, action_ids):
    """Replay a sequence of action ids from `state`, applying each one.

    Fails loudly (with a clear message) if any action's precondition
    is not satisfied at the point it's attempted - this is exactly
    the "path validation" PRD Section 25.2 asks for.
    """
    for action_id in action_ids:
        action = registry.get_action_by_id(action_id)
        assert action.preconditions(state), (
            f"Precondition failed for '{action_id}' in state: {state}"
        )
        state = action.effects(state)
    return state


def test_route_1_clock_first():
    registry = build_registry()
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
    final_state = play_route(INITIAL_STATE, registry, route)
    assert is_goal(final_state)


def test_route_2_painting_first():
    registry = build_registry()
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
    final_state = play_route(INITIAL_STATE, registry, route)
    assert is_goal(final_state)


def test_route_3_bookshelf_first():
    registry = build_registry()
    route = [
        "search_bookshelf",
        "read_journal",
        "remove_painting",
        "enter_safe_code",
        "inspect_safe",
        "use_brass_key_on_cabinet",
        "inspect_cabinet",
        "use_exit_key_on_door",
        "move_to_exit",
    ]
    final_state = play_route(INITIAL_STATE, registry, route)
    assert is_goal(final_state)


def test_route_4_mixed():
    registry = build_registry()
    route = [
        "inspect_clock",
        "inspect_painting",
        "remove_painting",
        "solve_clock_puzzle",
        "inspect_clock_compartment",
        "enter_safe_code",
        "inspect_safe",
        "use_brass_key_on_cabinet",
        "inspect_cabinet",
        "use_exit_key_on_door",
        "move_to_exit",
    ]
    final_state = play_route(INITIAL_STATE, registry, route)
    assert is_goal(final_state)


def test_three_opening_branches_available_from_initial_state():
    """PRD 12.1 requires at least 3 meaningful opening choices."""
    registry = build_registry()
    successors = get_successors(INITIAL_STATE, registry)
    action_ids = {action.id for _, action in successors}

    assert "inspect_clock" in action_ids
    assert "inspect_painting" in action_ids
    assert "search_bookshelf" in action_ids


def test_enter_safe_code_blocked_without_knowing_code():
    """Sanity check: you cannot enter the safe code before discovering it."""
    registry = build_registry()
    action = registry.get_action_by_id("enter_safe_code")
    assert action.preconditions(INITIAL_STATE) is False


def test_move_to_exit_blocked_before_exit_unlocked():
    """Sanity check: you cannot leave before the exit is unlocked."""
    registry = build_registry()
    action = registry.get_action_by_id("move_to_exit")
    assert action.preconditions(INITIAL_STATE) is False


def test_goal_not_met_at_initial_state():
    assert is_goal(INITIAL_STATE) is False