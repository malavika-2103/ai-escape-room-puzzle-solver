"""
ui/zoom_view.py

Enlarged "zoomed in" view for puzzle objects (clock, safe): crops a
region of the existing background image around the object, scales it
up, and shows a single action button plus a Back button.

Pure logic (crop rect computation) is separated from drawing, so it
can be unit tested without a Pygame display.
"""

from typing import Tuple

import pygame

ZOOM_MARGIN = 40  # extra pixels of context around the object's hotspot
ZOOM_VIEW_RECT = pygame.Rect(112, 40, 800, 460)  # where the zoomed image is drawn

BACKDROP_COLOR = (0, 0, 0, 190)
FRAME_BORDER_COLOR = (200, 165, 90)
BUTTON_BG_COLOR = (55, 42, 30)
BUTTON_BORDER_COLOR = (200, 165, 90)
BUTTON_TEXT_COLOR = (235, 210, 150)
BUTTON_DISABLED_TEXT_COLOR = (140, 130, 120)

ACTION_BUTTON_RECT = pygame.Rect(312, 520, 400, 50)
BACK_BUTTON_RECT = pygame.Rect(462, 580, 100, 40)


def get_zoom_crop_rect(
    object_rect: Tuple[int, int, int, int],
    image_width: int,
    image_height: int,
) -> pygame.Rect:
    """Compute the crop region for zooming into `object_rect`, expanded
    by ZOOM_MARGIN on each side, clamped to stay within the image
    bounds (image_width x image_height).
    """
    rect = pygame.Rect(*object_rect).inflate(ZOOM_MARGIN * 2, ZOOM_MARGIN * 2)
    rect.left = max(0, rect.left)
    rect.top = max(0, rect.top)
    if rect.right > image_width:
        rect.right = image_width
    if rect.bottom > image_height:
        rect.bottom = image_height
    return rect


def draw_zoom_view(
    screen: pygame.Surface,
    background_image: pygame.Surface,
    title_font: pygame.font.Font,
    button_font: pygame.font.Font,
    object_label: str,
    object_rect: Tuple[int, int, int, int],
    action_button_text: str,
    action_available: bool,
) -> None:
    """Draw the full zoomed-in view: dark backdrop, cropped/scaled
    image, title, action button (dimmed if unavailable), and Back
    button.
    """
    backdrop = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    backdrop.fill(BACKDROP_COLOR)
    screen.blit(backdrop, (0, 0))

    crop_rect = get_zoom_crop_rect(
        object_rect, background_image.get_width(), background_image.get_height()
    )
    cropped = background_image.subsurface(crop_rect).copy()
    scaled = pygame.transform.smoothscale(
        cropped, (ZOOM_VIEW_RECT.width, ZOOM_VIEW_RECT.height)
    )
    screen.blit(scaled, ZOOM_VIEW_RECT.topleft)
    pygame.draw.rect(screen, FRAME_BORDER_COLOR, ZOOM_VIEW_RECT, width=3)

    title_surface = title_font.render(object_label, True, BUTTON_TEXT_COLOR)
    screen.blit(title_surface, (ZOOM_VIEW_RECT.x, ZOOM_VIEW_RECT.y - 32))

    pygame.draw.rect(screen, BUTTON_BG_COLOR, ACTION_BUTTON_RECT)
    pygame.draw.rect(screen, BUTTON_BORDER_COLOR, ACTION_BUTTON_RECT, width=2)
    text_color = BUTTON_TEXT_COLOR if action_available else BUTTON_DISABLED_TEXT_COLOR
    action_surface = button_font.render(action_button_text, True, text_color)
    action_pos = action_surface.get_rect(center=ACTION_BUTTON_RECT.center)
    screen.blit(action_surface, action_pos)

    pygame.draw.rect(screen, BUTTON_BG_COLOR, BACK_BUTTON_RECT)
    pygame.draw.rect(screen, BUTTON_BORDER_COLOR, BACK_BUTTON_RECT, width=2)
    back_surface = button_font.render("Back", True, BUTTON_TEXT_COLOR)
    back_pos = back_surface.get_rect(center=BACK_BUTTON_RECT.center)
    screen.blit(back_surface, back_pos)