"""
ui/analysis_view.py

Analysis screen (PRD Sections 20-21): displays a ComparisonReport
(built in analysis/comparison.py, Step 11) - player cost, AI optimal
cost, efficiency, cost gap, action gap, mistakes, and revisits.

Pure rendering only - never computes the comparison itself, only
displays an already-built ComparisonReport.
"""

import pygame

from analysis.comparison import ComparisonReport

HEADER_COLOR = (255, 220, 150)
TEXT_COLOR = (210, 235, 210)
GOOD_COLOR = (140, 230, 140)
WARN_COLOR = (255, 190, 120)
PANEL_COLOR = (10, 20, 15, 235)


def draw_analysis_panel(
    screen: pygame.Surface,
    font: pygame.font.Font,
    header_font: pygame.font.Font,
    report: ComparisonReport,
    panel_rect: pygame.Rect,
) -> None:
    panel_surface = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
    panel_surface.fill(PANEL_COLOR)
    screen.blit(panel_surface, (panel_rect.x, panel_rect.y))

    x = panel_rect.x + 16
    y = panel_rect.y + 12

    screen.blit(header_font.render("PLAYER VS AI ANALYSIS", True, HEADER_COLOR), (x, y))
    y += 30

    lines = [
        f"Player completed run: {report.player_completed}",
        f"Player actions taken: {report.player_action_count}",
        f"Player total cost:    {report.player_cost}",
        f"Player mistakes:      {report.player_mistake_count}",
        f"Player revisits:      {report.player_revisit_count}",
        "",
        f"AI optimal cost:      {report.ai_optimal_cost}",
        f"AI action count:      {report.ai_action_count}",
    ]
    for line in lines:
        screen.blit(font.render(line, True, TEXT_COLOR), (x, y))
        y += 22

    y += 8
    if report.efficiency_percent is None:
        note = (
            "Run not yet complete - efficiency is only reported"
            if not report.player_completed
            else "No valid comparison available"
        )
        screen.blit(font.render(note, True, WARN_COLOR), (x, y))
        return

    efficiency_color = GOOD_COLOR if report.efficiency_percent >= 90 else WARN_COLOR
    result_lines = [
        f"Efficiency: {report.efficiency_percent:.1f}%",
        f"Cost gap:   {report.cost_gap}  (extra cost vs. optimal)",
        f"Action gap: {report.action_gap}  (extra actions vs. optimal)",
    ]
    screen.blit(header_font.render(result_lines[0], True, efficiency_color), (x, y))
    y += 26
    for line in result_lines[1:]:
        screen.blit(font.render(line, True, TEXT_COLOR), (x, y))
        y += 22