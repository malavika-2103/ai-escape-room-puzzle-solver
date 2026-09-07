"""
ui/zoom_view.py

Enlarged "zoomed in" view for puzzle objects (clock, safe). Uses a
dedicated image per object if one exists on disk; otherwise falls
back to cropping/scaling the main room background. Images are fit
into the zoom frame preserving aspect ratio (letterboxed), never
stretched/distorted.
"""

import os
from typing import Dict, Optional, Tuple

import pygame

ZOOM_MARGIN = 40  # extra context margin when falling back to a crop
ZOOM_VIEW_RECT = pygame.Rect(262, 30, 500, 460)  # square-ish frame

BACKDROP_COLOR = (0, 0, 0, 190)
FRAME_BG_COLOR = (20, 15, 12)
FRAME_BORDER_COLOR = (200, 165, 90)
BUTTON_BG_COLOR = (55, 42, 30)
BUTTON_BORDER_COLOR = (200, 165, 90)
BUTTON_TEXT_COLOR = (235, 210, 150)
BUTTON_DISABLED_TEXT_COLOR = (140, 130, 120)

ACTION_BUTTON_RECT = pygame.Rect(312, 520, 400, 50)
BACK_BUTTON_RECT = pygame.Rect(462, 580, 100, 40)

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "backgrounds")
OBJECT_IMAGE_FILENAMES: Dict[str, str] = {
    "clock": "zoom_clock.png",
    "safe": "zoom_safe.png",
    "cabinet": "zoom_cabinet.png",
    "painting": "zoom_painting.png",
    "bookshelf": "zoom_bookshelf.png",
    "exit_door": "zoom_exit_door.png",
}

_image_cache: Dict[str, Optional[pygame.Surface]] = {}


def get_zoom_crop_rect(
    object_rect: Tuple[int, int, int, int],
    image_width: int,
    image_height: int,
) -> pygame.Rect:
    """Fallback crop region around `object_rect` when no dedicated
    zoom image exists for an object. Expanded by ZOOM_MARGIN, clamped
    to stay within the source image bounds.
    """
    rect = pygame.Rect(*object_rect).inflate(ZOOM_MARGIN * 2, ZOOM_MARGIN * 2)
    rect.left = max(0, rect.left)
    rect.top = max(0, rect.top)
    if rect.right > image_width:
        rect.right = image_width
    if rect.bottom > image_height:
        rect.bottom = image_height
    return rect


def compute_letterboxed_rect(
    image_size: Tuple[int, int], target_rect: pygame.Rect
) -> Tuple[int, int, int, int]:
    """Return (x, y, width, height) for drawing an image of `image_size`
    scaled to fit ENTIRELY inside `target_rect` while preserving its
    aspect ratio, centered within the target.
    """
    img_w, img_h = image_size
    scale = min(target_rect.width / img_w, target_rect.height / img_h)
    new_w = round(img_w * scale)
    new_h = round(img_h * scale)
    x = target_rect.x + (target_rect.width - new_w) // 2
    y = target_rect.y + (target_rect.height - new_h) // 2
    return x, y, new_w, new_h


def _load_object_image(object_name: str) -> Optional[pygame.Surface]:
    """Load and cache a dedicated zoom image for `object_name`, or
    return None if no file exists for it.
    """
    if object_name in _image_cache:
        return _image_cache[object_name]

    filename = OBJECT_IMAGE_FILENAMES.get(object_name)
    image = None
    if filename:
        path = os.path.join(ASSETS_DIR, filename)
        if os.path.exists(path):
            image = pygame.image.load(path).convert()

    _image_cache[object_name] = image
    return image


def draw_zoom_view(
    screen: pygame.Surface,
    background_image: pygame.Surface,
    title_font: pygame.font.Font,
    button_font: pygame.font.Font,
    object_name: str,
    object_label: str,
    object_rect: Tuple[int, int, int, int],
    action_button_text: str,
    action_available: bool,
) -> None:
    """Draw the full zoomed-in view: dark backdrop, the object's image
    (dedicated art if available, else a cropped/scaled fallback),
    title, action button (dimmed if unavailable), and Back button.
    """
    backdrop = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    backdrop.fill(BACKDROP_COLOR)
    screen.blit(backdrop, (0, 0))

    pygame.draw.rect(screen, FRAME_BG_COLOR, ZOOM_VIEW_RECT)

    dedicated_image = _load_object_image(object_name)
    if dedicated_image is not None:
        x, y, w, h = compute_letterboxed_rect(dedicated_image.get_size(), ZOOM_VIEW_RECT)
        scaled = pygame.transform.smoothscale(dedicated_image, (w, h))
        screen.blit(scaled, (x, y))
    else:
        crop_rect = get_zoom_crop_rect(
            object_rect, background_image.get_width(), background_image.get_height()
        )
        cropped = background_image.subsurface(crop_rect).copy()
        x, y, w, h = compute_letterboxed_rect(cropped.get_size(), ZOOM_VIEW_RECT)
        scaled = pygame.transform.smoothscale(cropped, (w, h))
        screen.blit(scaled, (x, y))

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