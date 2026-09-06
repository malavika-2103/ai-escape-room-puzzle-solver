"""
ui/room_view.py

Draws the study room: six interactive objects (clock, painting,
bookshelf, safe, cabinet, exit door) as labeled, color-coded
rectangles, and maps mouse clicks on them to the relevant next action
for that object, based on the CURRENT GameState.

This module only draws and detects clicks - it never decides game
logic itself. All actual state changes still go through GameEngine,
exactly as they do for AI Solver Mode (PRD Section 16).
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
    "cabinet": "Cabinet",
    "exit_door": "Exit Door",
}

OBJECT_RECTS: Dict[str, Tuple[int, int, int, int]] = {
    "clock": (80, 80, 180, 260),
    "painting": (320, 80, 180, 180),
    "bookshelf": (560, 80, 180, 300),
    "safe": (320, 320, 180, 180),
    "cabinet": (80, 400, 180, 180),
    "exit_door": (760, 380, 120, 220),
}

FILL_COLOR = (60, 50, 42)
TEXT_COLOR = (230, 225, 210)

# Border colors by status - lets you read object state at a glance.
LOCKED_BORDER_COLOR = (110, 105, 100)     # grey - not reachable yet
AVAILABLE_BORDER_COLOR = (220, 190, 90)   # gold - something to do now
COMPLETE_BORDER_COLOR = (110, 200, 130)   # green - fully finished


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
    """True if this object hasn't become reachable yet at all - i.e.
    its prerequisites (from a DIFFERENT object/branch) haven't been
    met. Only Safe, Cabinet, and Exit Door can ever be locked, since
    Clock/Painting/Bookshelf's first action has no precondition.
    """
    if object_name == "safe":
        return "safe" not in state.unlocked_objects
    if object_name == "cabinet":
        return "cabinet" not in state.unlocked_objects and "brass_key" not in state.inventory
    if object_name == "exit_door":
        return "exit" not in state.unlocked_objects and "exit_key" not in state.inventory
    return False


def get_object_status(
    object_name: str, state: GameState, registry
) -> Tuple[str, Tuple[int, int, int]]:
    """Return (status_text, border_color) for this object right now."""
    next_action_id = get_next_action_id_for_object(object_name, state, registry)
    if next_action_id is not None:
        return next_action_id, AVAILABLE_BORDER_COLOR
    if is_object_locked(object_name, state):
        return "(locked)", LOCKED_BORDER_COLOR
    return "(complete)", COMPLETE_BORDER_COLOR


def get_object_at_position(pos: Tuple[int, int]) -> Optional[str]:
    """Return the object name whose rect contains `pos`, or None."""
    for object_name, rect_values in OBJECT_RECTS.items():
        if pygame.Rect(*rect_values).collidepoint(pos):
            return object_name
    return None


def draw_room(screen: pygame.Surface, font: pygame.font.Font, state: GameState, registry) -> None:
    """Draw every object, labeled with its name and its current status,
    with a border color reflecting locked/available/complete.
    """
    for object_name, rect_values in OBJECT_RECTS.items():
        rect = pygame.Rect(*rect_values)
        status_text, border_color = get_object_status(object_name, state, registry)

        pygame.draw.rect(screen, FILL_COLOR, rect)
        pygame.draw.rect(screen, border_color, rect, width=3)

        label_surface = font.render(OBJECT_LABELS[object_name], True, TEXT_COLOR)
        status_surface = font.render(status_text, True, border_color)

        screen.blit(label_surface, (rect.x + 8, rect.y + 8))
        screen.blit(status_surface, (rect.x + 8, rect.y + rect.height - 24))