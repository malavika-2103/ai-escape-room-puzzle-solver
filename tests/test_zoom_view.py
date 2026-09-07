"""
tests/test_zoom_view.py

Tests for the pure crop-rect logic in ui/zoom_view.py. Does not touch
the Pygame display - pygame.Rect works fine without pygame.init().
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ui.zoom_view import get_zoom_crop_rect


def test_crop_rect_expands_around_object_with_margin():
    object_rect = (200, 100, 80, 200)  # x, y, w, h
    crop = get_zoom_crop_rect(object_rect, image_width=1024, image_height=640)

    assert crop.left < 200
    assert crop.top < 100
    assert crop.right > 280
    assert crop.bottom > 300


def test_crop_rect_is_clamped_to_image_bounds_near_left_edge():
    object_rect = (5, 5, 50, 50)
    crop = get_zoom_crop_rect(object_rect, image_width=1024, image_height=640)

    assert crop.left == 0
    assert crop.top == 0


def test_crop_rect_is_clamped_to_image_bounds_near_right_edge():
    object_rect = (990, 600, 30, 30)
    crop = get_zoom_crop_rect(object_rect, image_width=1024, image_height=640)

    assert crop.right == 1024
    assert crop.bottom == 640