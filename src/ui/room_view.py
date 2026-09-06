"""
ui/room_view.py

Defines invisible interactive hotspots over the pixel-art study room
background (drawn separately in main.py) and maps mouse clicks to the
relevant next action for that object, based on the CURRENT GameState.

This module never decides game logic itself - it only detects clicks
and reports "next action" info. All actual state changes still go
through GameEngine (PRD Section 16).
"""

from typing import Dict, List, Optional, Tuple

import pygame

from game.state import GameState

OBJECT_ACTION_SEQUENCES: Dict[str, List[str]] = {
    "clock": ["inspect_clock", "solve_clock_puzzle", "inspect_clock_compartment"],
    "painting": ["inspect_painting", "remove_painting"],
    "bookshelf": ["search_bookshelf", "read_journal"],
    "safe": ["enter_safe_code", "inspect_safe"],
    "cabinet": ["use_brass_key_on_cabinet", "inspect_cabinet"],
    "exit_door": ["use_exit_key_on_door", "move_to_exit"],
}

OBJECT_LABELS: Dict[str, str] = {
    "clock": "Grandfather Clock",
    "painting": "Painting",
    "bookshelf": "Bookshelf",
    "safe": "Safe",
    "cabinet": "Cabinet (padlocked stand)",
    "exit_door": "Exit Door",
}

# Hotspot rectangles, calibrated to the 1024x640 scaled background image
# (read directly off the original 1586x992 artwork's coordinates).
OBJECT_RECTS: Dict[str, Tuple[int, int, int, int]] = {
    "clock": (174, 77, 81, 213),
    "cabinet": (139, 297, 152, 123),
    "painting": (410, 102, 125, 156),
    "safe": (425, 296, 116, 122),
    "bookshelf": (619, 116, 184, 356),
    "exit_door": (871, 173, 140, 339),
}

HOTSPOT_DEBUG_COLOR = (255, 60, 60)


def get_next_action_id_for_object(
    object_name: str, state: GameState, registry
) -> Optional[str]:
    """Return the first action id in this object's sequence whose
    precondition currently holds, or None if none of them do.
    """
    for action_id in OBJECT_ACTION_SEQUENCES[object_name]:
        action = registry.get_action_by_id(action_id)
        if action.preconditions(state):
            return action_id
    return None


def is_object_locked(object_name: str, state: GameState) -> bool:
    """True if this object hasn't become reachable yet at all."""
    if object_name == "safe":
        return "safe" not in state.unlocked_objects
    if object_name == "cabinet":
        return "cabinet" not in state.unlocked_objects and "brass_key" not in state.inventory
    if object_name == "exit_door":
        return "exit" not in state.unlocked_objects and "exit_key" not in state.inventory
    return False


def get_object_status(
    object_name: str, state: GameState, registry
) -> str:
    """Return a short status string for this object right now:
    the next action id, "(locked)", or "(complete)".
    """
    next_action_id = get_next_action_id_for_object(object_name, state, registry)
    if next_action_id is not None:
        return next_action_id
    if is_object_locked(object_name, state):
        return "(locked)"
    return "(complete)"


def get_object_at_position(pos: Tuple[int, int]) -> Optional[str]:
    """Return the object name whose hotspot rect contains `pos`, or None."""
    for object_name, rect_values in OBJECT_RECTS.items():
        if pygame.Rect(*rect_values).collidepoint(pos):
            return object_name
    return None


def draw_hotspot_debug_outlines(screen: pygame.Surface) -> None:
    """Draw thin outlines around every hotspot - for calibration only.
    Toggle this on/off with a debug key; never shown in normal play.
    """
    for rect_values in OBJECT_RECTS.values():
        pygame.draw.rect(screen, HOTSPOT_DEBUG_COLOR, pygame.Rect(*rect_values), width=1)