"""
ui/room_view.py

Draws the study room: six interactive objects (clock, painting,
bookshelf, safe, cabinet, exit door) as labeled rectangles, and maps
mouse clicks on them to the relevant next action for that object,
based on the CURRENT GameState.

This module only draws and detects clicks - it never decides game
logic itself. All actual state changes still go through GameEngine,
exactly as they do for AI Solver Mode. This keeps player and AI using
identical rules (PRD Section 16).
"""

from typing import Dict, List, Optional, Tuple

import pygame

from game.state import GameState

# Each object maps to the ordered list of actions relevant to it.
# We show whichever one is the FIRST action in this list whose
# precondition currently holds - i.e. "the next meaningful thing to
# do with this object right now."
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

# Simple fixed layout: object -> (x, y, width, height) on screen.
OBJECT_RECTS: Dict[str, Tuple[int, int, int, int]] = {
    "clock": (80, 80, 180, 260),
    "painting": (320, 80, 180, 180),
    "bookshelf": (560, 80, 180, 300),
    "safe": (320, 320, 180, 180),
    "cabinet": (80, 400, 180, 180),
    "exit_door": (760, 380, 120, 220),
}

OBJECT_COLOR = (90, 75, 60)
OBJECT_BORDER_COLOR = (200, 180, 140)
TEXT_COLOR = (230, 225, 210)


def get_next_action_id_for_object(
    object_name: str, state: GameState, registry
) -> Optional[str]:
    """Return the first action id in this object's sequence whose
    precondition currently holds, or None if none of them do
    (e.g. the object's whole sequence is already complete).
    """
    for action_id in OBJECT_ACTION_SEQUENCES[object_name]:
        action = registry.get_action_by_id(action_id)
        if action.preconditions(state):
            return action_id
    return None


def get_object_at_position(pos: Tuple[int, int]) -> Optional[str]:
    """Return the object name whose rect contains `pos`, or None."""
    for object_name, rect_values in OBJECT_RECTS.items():
        if pygame.Rect(*rect_values).collidepoint(pos):
            return object_name
    return None


def draw_room(screen: pygame.Surface, font: pygame.font.Font, state: GameState, registry) -> None:
    """Draw every object, labeled with its name and its current next
    action (or "Done" if nothing further applies to it right now).
    """
    for object_name, rect_values in OBJECT_RECTS.items():
        rect = pygame.Rect(*rect_values)
        pygame.draw.rect(screen, OBJECT_COLOR, rect)
        pygame.draw.rect(screen, OBJECT_BORDER_COLOR, rect, width=2)

        next_action_id = get_next_action_id_for_object(object_name, state, registry)
        label = OBJECT_LABELS[object_name]
        status = next_action_id if next_action_id else "(done)"

        label_surface = font.render(label, True, TEXT_COLOR)
        status_surface = font.render(status, True, TEXT_COLOR)

        screen.blit(label_surface, (rect.x + 8, rect.y + 8))
        screen.blit(status_surface, (rect.x + 8, rect.y + rect.height - 24))