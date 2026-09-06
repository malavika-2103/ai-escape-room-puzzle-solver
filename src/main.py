"""
main.py

Entry point for the AI Escape Room Puzzle Solver.

Step B: room is now the actual pixel-art background image, with
invisible interactive hotspots (toggle outlines with H for
calibration). AI Solver Mode (S), Debug/Professor Mode (D), and
Analysis screen (A) all continue to work exactly as before.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

import pygame

from game.puzzles import build_registry, is_goal
from game.engine import GameEngine
from ui.room_view import (
    get_object_at_position,
    get_next_action_id_for_object,
    get_object_status,
    draw_hotspot_debug_outlines,
)
from ui.debug_view import draw_debug_panel
from ui.analysis_view import draw_analysis_panel
from ai.solver import get_solver_path, run_search_and_report
from analysis.comparison import compare_player_to_ai

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 640
BACKGROUND_IMAGE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "assets", "backgrounds", "study_room.png"
)
FRAMES_PER_SECOND = 60
MESSAGE_COLOR = (255, 220, 150)
SOLVER_MESSAGE_COLOR = (150, 220, 255)
SOLVER_STEP_INTERVAL_MS = 700
DEBUG_PANEL_RECT = pygame.Rect(WINDOW_WIDTH - 420, 20, 400, 560)
ANALYSIS_PANEL_RECT = pygame.Rect(WINDOW_WIDTH - 420, 20, 400, 320)


def main() -> None:
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AI Escape Room Puzzle Solver")

    background_image = pygame.image.load(BACKGROUND_IMAGE_PATH).convert()
    background_image = pygame.transform.scale(background_image, (WINDOW_WIDTH, WINDOW_HEIGHT))

    font = pygame.font.SysFont(None, 22)
    message_font = pygame.font.SysFont(None, 28)
    hint_font = pygame.font.SysFont(None, 20)
    debug_font = pygame.font.SysFont("consolas", 16)
    debug_header_font = pygame.font.SysFont("consolas", 18, bold=True)
    analysis_font = pygame.font.SysFont("consolas", 17)
    analysis_header_font = pygame.font.SysFont("consolas", 19, bold=True)

    registry = build_registry()
    engine = GameEngine(registry)

    clock = pygame.time.Clock()
    running = True
    message = "Click an object. S=Solver, D=Debug, A=Analysis, H=Hotspots."

    solver_active = False
    solver_path = []
    solver_index = 0
    last_solver_step_time = 0

    debug_active = False
    last_search_report = None

    analysis_active = False
    last_comparison_report = None

    show_hotspots = False

    def refresh_debug_report():
        nonlocal last_search_report
        last_search_report = run_search_and_report(engine.current_state, registry)

    def refresh_analysis_report():
        nonlocal last_comparison_report
        last_comparison_report = compare_player_to_ai(
            engine.session, engine.start_state, registry
        )

    refresh_debug_report()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    if solver_active:
                        solver_active = False
                        message = "AI Solver Mode stopped."
                    else:
                        path = get_solver_path(engine.current_state, registry)
                        if path is None:
                            message = "This state is unsolvable (unexpected!)."
                        elif len(path) == 0:
                            message = "Already at the goal - nothing to solve."
                        else:
                            solver_active = True
                            solver_path = path
                            solver_index = 0
                            last_solver_step_time = pygame.time.get_ticks()
                            message = f"AI Solver Mode: computed {len(path)}-action solution. Running..."

                elif event.key == pygame.K_d:
                    debug_active = not debug_active
                    analysis_active = False
                    if debug_active:
                        refresh_debug_report()

                elif event.key == pygame.K_a:
                    analysis_active = not analysis_active
                    debug_active = False
                    if analysis_active:
                        refresh_analysis_report()

                elif event.key == pygame.K_h:
                    show_hotspots = not show_hotspots

            elif event.type == pygame.MOUSEBUTTONDOWN and not solver_active:
                object_name = get_object_at_position(event.pos)
                if object_name is not None:
                    action_id = get_next_action_id_for_object(
                        object_name, engine.current_state, registry
                    )
                    if action_id is None:
                        message = f"Nothing more to do with the {object_name} right now."
                    else:
                        log = engine.attempt_action(action_id)
                        if log.is_valid:
                            message = f"Did: {action_id} (cost {log.cost})"
                            if debug_active:
                                refresh_debug_report()
                            if analysis_active:
                                refresh_analysis_report()
                        else:
                            message = f"Can't do that yet: {action_id}"

        if solver_active:
            now = pygame.time.get_ticks()
            if now - last_solver_step_time >= SOLVER_STEP_INTERVAL_MS:
                if solver_index < len(solver_path):
                    action = solver_path[solver_index]
                    log = engine.attempt_action(action.id)
                    solver_index += 1
                    last_solver_step_time = now
                    message = (
                        f"AI Solver Mode: step {solver_index}/{len(solver_path)} "
                        f"- {action.id} (cost {log.cost})"
                    )
                    if debug_active:
                        refresh_debug_report()
                    if analysis_active:
                        refresh_analysis_report()
                else:
                    solver_active = False
                    message = "AI Solver Mode finished."

        if is_goal(engine.current_state):
            solver_active = False
            message = f"You escaped! Total cost: {engine.session.total_cost()}"

        screen.blit(background_image, (0, 0))
        if show_hotspots:
            draw_hotspot_debug_outlines(screen)
            mouse_x, mouse_y = pygame.mouse.get_pos()
            coord_text = f"mouse: ({mouse_x}, {mouse_y})"
            coord_surface = hint_font.render(coord_text, True, (255, 255, 0))
            screen.blit(coord_surface, (mouse_x + 12, mouse_y + 12))

        color = SOLVER_MESSAGE_COLOR if solver_active else MESSAGE_COLOR
        screen.blit(message_font.render(message, True, color), (20, WINDOW_HEIGHT - 60))
        screen.blit(
            hint_font.render("S=Solver  D=Debug  A=Analysis  H=Hotspots", True, (140, 130, 120)),
            (20, WINDOW_HEIGHT - 30),
        )

        if debug_active:
            draw_debug_panel(
                screen, debug_font, debug_header_font,
                engine.current_state, engine.get_available_actions(),
                is_goal(engine.current_state), last_search_report, DEBUG_PANEL_RECT,
            )

        if analysis_active and last_comparison_report is not None:
            draw_analysis_panel(
                screen, analysis_font, analysis_header_font,
                last_comparison_report, ANALYSIS_PANEL_RECT,
            )

        pygame.display.flip()
        clock.tick(FRAMES_PER_SECOND)

    pygame.quit()


if __name__ == "__main__":
    main()