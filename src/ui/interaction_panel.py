"""
ui/interaction_panel.py

A small, Victorian-styled contextual panel that appears near a
clicked object, showing its name and a status message, then
auto-dismisses after a short delay. Replaces plain bottom-line text
feedback with something that feels like part of the room.

Pure rendering only - never decides game logic. main.py owns the
panel's state (which object, what message, when it expires).
"""

from typing import Optional, Tuple

import pygame

PANEL_WIDTH = 280
PANEL_HEIGHT = 90
PANEL_BG_COLOR = (35, 26, 18, 235)       # warm dark wood, semi-transparent
PANEL_BORDER_COLOR = (200, 165, 90)       # muted gold
TITLE_COLOR = (235, 205, 140)
MESSAGE_COLOR = (225, 215, 200)

PANEL_DISPLAY_DURATION_MS = 3000


def compute_panel_position(
    anchor_center: Tuple[int, int], screen_width: int, screen_height: int
) -> Tuple[int, int]:
    """Position the panel near `anchor_center`, clamped so it always
    stays fully within the screen.
    """
    x = anchor_center[0] + 20
    y = anchor_center[1] - PANEL_HEIGHT // 2

    x = max(10, min(x, screen_width - PANEL_WIDTH - 10))
    y = max(10, min(y, screen_height - PANEL_HEIGHT - 10))
    return x, y


def draw_interaction_panel(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    message_font: pygame.font.Font,
    object_label: str,
    message: str,
    anchor_center: Tuple[int, int],
) -> None:
    """Draw the panel once, at a position computed from `anchor_center`.
    Caller is responsible for only calling this while the panel should
    still be visible (i.e. before its expiry time).
    """
    x, y = compute_panel_position(
        anchor_center, screen.get_width(), screen.get_height()
    )
    panel_rect = pygame.Rect(x, y, PANEL_WIDTH, PANEL_HEIGHT)

    panel_surface = pygame.Surface((PANEL_WIDTH, PANEL_HEIGHT), pygame.SRCALPHA)
    panel_surface.fill(PANEL_BG_COLOR)
    screen.blit(panel_surface, (x, y))
    pygame.draw.rect(screen, PANEL_BORDER_COLOR, panel_rect, width=2)

    title_surface = title_font.render(object_label, True, TITLE_COLOR)
    screen.blit(title_surface, (x + 12, y + 10))

    # Wrap the message across up to 2 lines if it's long.
    words = message.split(" ")
    lines = []
    current_line = ""
    max_chars_per_line = 34
    for word in words:
        if len(current_line) + len(word) + 1 <= max_chars_per_line:
            current_line = f"{current_line} {word}".strip()
        else:
            lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    for i, line in enumerate(lines[:2]):
        line_surface = message_font.render(line, True, MESSAGE_COLOR)
        screen.blit(line_surface, (x + 12, y + 38 + i * 20))