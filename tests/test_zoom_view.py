"""
tests/test_zoom_view.py

Tests for the pure crop-rect logic in ui/zoom_view.py. Does not touch
the Pygame display - pygame.Rect works fine without pygame.init().
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pygame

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

from ui.zoom_view import compute_letterboxed_rect


def test_letterbox_fits_wide_image_by_width():
    # A wide image inside a square-ish target should be limited by width.
    x, y, w, h = compute_letterboxed_rect((800, 200), pygame.Rect(0, 0, 400, 400))
    assert w == 400
    assert h == 100
    assert x == 0
    assert y == 150  # vertically centered


def test_letterbox_fits_tall_image_by_height():
    x, y, w, h = compute_letterboxed_rect((200, 800), pygame.Rect(0, 0, 400, 400))
    assert h == 400
    assert w == 100
    assert y == 0
    assert x == 150  # horizontally centered


def test_letterbox_near_square_image_fills_most_of_target():
    x, y, w, h = compute_letterboxed_rect((1320, 1191), pygame.Rect(0, 0, 500, 460))
    assert w <= 500
    assert h <= 460
    assert w == 500 or h == 460  # touches at least one dimension