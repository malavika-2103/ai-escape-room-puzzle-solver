"""
ui/debug_view.py

Debug / Professor Mode (PRD Section 30): displays the current
GameState in full, applicable actions, goal status, and the most
recent A* search report (g/h/f-related values, nodes
generated/expanded, frontier/closed set sizes, solution cost, search
time).

Pure rendering only - never decides any game logic itself.
"""

from typing import Any, Dict, List, Optional

import pygame

from game.state import GameState
from game.actions import Action

TEXT_COLOR = (200, 230, 255)
HEADER_COLOR = (255, 220, 150)
PANEL_COLOR = (10, 15, 25, 230)  # semi-transparent dark panel


def _render_lines(screen, font, lines, x, y, color=TEXT_COLOR, line_height=20):
    for i, line in enumerate(lines):
        surface = font.render(line, True, color)
        screen.blit(surface, (x, y + i * line_height))


def draw_debug_panel(
    screen: pygame.Surface,
    font: pygame.font.Font,
    header_font: pygame.font.Font,
    state: GameState,
    applicable_actions: List[Action],
    goal_reached: bool,
    search_report: Optional[Dict[str, Any]],
    panel_rect: pygame.Rect,
) -> None:
    panel_surface = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
    panel_surface.fill(PANEL_COLOR)
    screen.blit(panel_surface, (panel_rect.x, panel_rect.y))

    x = panel_rect.x + 16
    y = panel_rect.y + 12

    screen.blit(header_font.render("DEBUG / PROFESSOR MODE", True, HEADER_COLOR), (x, y))
    y += 28

    state_lines = [
        f"location: {state.location}",
        f"inventory: {sorted(state.inventory)}",
        f"discovered_clues: {sorted(state.discovered_clues)}",
        f"solved_puzzles: {sorted(state.solved_puzzles)}",
        f"unlocked_objects: {sorted(state.unlocked_objects)}",
        f"known_facts: {sorted(state.known_facts)}",
        f"goal reached: {goal_reached}",
    ]
    _render_lines(screen, font, state_lines, x, y)
    y += len(state_lines) * 20 + 10

    screen.blit(header_font.render("Applicable actions now:", True, HEADER_COLOR), (x, y))
    y += 22
    action_lines = (
        [f"- {a.id} (cost {a.cost})" for a in applicable_actions]
        if applicable_actions
        else ["(none)"]
    )
    _render_lines(screen, font, action_lines, x, y)
    y += len(action_lines) * 20 + 10

    screen.blit(header_font.render("Last A* search from this state:", True, HEADER_COLOR), (x, y))
    y += 22

    if search_report is None:
        _render_lines(screen, font, ["(no search run yet)"], x, y)
        return

    if search_report.get("already_at_goal"):
        _render_lines(screen, font, ["Already at goal - nothing to search."], x, y)
        return

    if not search_report.get("solvable"):
        _render_lines(screen, font, ["UNSOLVABLE from this state."], x, y)
        return

    search_lines = [
        f"h(start) = {search_report['h_start']}",
        f"f(start) = g+h = {search_report['f_start']}  (g(start) is always 0)",
        f"solution length: {search_report['solution_length']} actions",
        f"solution cost (optimal g at goal): {search_report['solution_cost']}",
        f"nodes generated: {search_report['nodes_generated']}",
        f"nodes expanded: {search_report['nodes_expanded']}",
        f"open set size (at end): {search_report['open_set_size']}",
        f"closed set size (at end): {search_report['closed_set_size']}",
        f"max frontier size: {search_report['max_frontier_size']}",
        f"search time: {search_report['search_time_ms']:.3f} ms",
    ]
    _render_lines(screen, font, search_lines, x, y)