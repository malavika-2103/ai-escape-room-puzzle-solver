"""
main.py

Entry point for the AI Escape Room Puzzle Solver.

Step D: clicking the Clock or Safe opens an enlarged zoomed-in view
with a clear action button and a Back button, instead of resolving
instantly. All other objects keep the simple click-and-panel
interaction from Step C. Zooming never bypasses GameEngine - the
action button calls the exact same engine.attempt_action used
everywhere else.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

import pygame

from game.puzzles import build_registry, is_goal
from game.engine import GameEngine
from ui.room_view import (
    OBJECT_RECTS,
    OBJECT_LABELS,
    get_object_at_position,
    get_next_action_id_for_object,
    draw_hotspot_debug_outlines,
)
from ui.debug_view import draw_debug_panel
from ui.analysis_view import draw_analysis_panel
from ui.interaction_panel import draw_interaction_panel, PANEL_DISPLAY_DURATION_MS
from ui.zoom_view import draw_zoom_view, ACTION_BUTTON_RECT, BACK_BUTTON_RECT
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

# Objects that open an enlarged "zoom" view instead of resolving instantly.
# All six objects now open an enlarged "zoom" view with dedicated art.
ZOOMABLE_OBJECTS = {"clock", "safe", "cabinet", "painting", "bookshelf", "exit_door"}


def rect_center(rect_values):
    return pygame.Rect(*rect_values).center


def main() -> None:
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AI Escape Room Puzzle Solver")

    background_image = pygame.image.load(BACKGROUND_IMAGE_PATH).convert()
    background_image = pygame.transform.scale(background_image, (WINDOW_WIDTH, WINDOW_HEIGHT))

    font = pygame.font.SysFont(None, 22)
    hint_font = pygame.font.SysFont(None, 20)
    debug_font = pygame.font.SysFont("consolas", 16)
    debug_header_font = pygame.font.SysFont("consolas", 18, bold=True)
    analysis_font = pygame.font.SysFont("consolas", 17)
    analysis_header_font = pygame.font.SysFont("consolas", 19, bold=True)
    panel_title_font = pygame.font.SysFont("georgia", 18, bold=True)
    panel_message_font = pygame.font.SysFont("georgia", 15)
    zoom_title_font = pygame.font.SysFont("georgia", 22, bold=True)
    zoom_button_font = pygame.font.SysFont("georgia", 18, bold=True)

    registry = build_registry()
    engine = GameEngine(registry)

    clock = pygame.time.Clock()
    running = True

    solver_active = False
    solver_path = []
    solver_index = 0
    last_solver_step_time = 0

    debug_active = False
    last_search_report = None

    analysis_active = False
    last_comparison_report = None

    show_hotspots = False

    panel_object = None
    panel_message = ""
    panel_expires_at = 0

    active_zoom_object = None  # None = normal room view

    def refresh_debug_report():
        nonlocal last_search_report
        last_search_report = run_search_and_report(engine.current_state, registry)

    def refresh_analysis_report():
        nonlocal last_comparison_report
        last_comparison_report = compare_player_to_ai(
            engine.session, engine.start_state, registry
        )

    def show_panel(object_name, message):
        nonlocal panel_object, panel_message, panel_expires_at
        panel_object = object_name
        panel_message = message
        panel_expires_at = pygame.time.get_ticks() + PANEL_DISPLAY_DURATION_MS

    def perform_object_action(object_name):
        action_id = get_next_action_id_for_object(object_name, engine.current_state, registry)
        if action_id is None:
            show_panel(object_name, "Nothing more to do here.")
            return
        log = engine.attempt_action(action_id)
        if log.is_valid:
            show_panel(object_name, f"{action_id} (cost {log.cost})")
            if debug_active:
                refresh_debug_report()
            if analysis_active:
                refresh_analysis_report()
        else:
            show_panel(object_name, "Can't do that yet.")

    refresh_debug_report()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    if solver_active:
                        solver_active = False
                    else:
                        active_zoom_object = None
                        path = get_solver_path(engine.current_state, registry)
                        if path is None:
                            show_panel(None, "This state is unsolvable (unexpected!).")
                        elif len(path) == 0:
                            show_panel(None, "Already at the goal - nothing to solve.")
                        else:
                            solver_active = True
                            solver_path = path
                            solver_index = 0
                            last_solver_step_time = pygame.time.get_ticks()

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

                elif event.key == pygame.K_ESCAPE and active_zoom_object is not None:
                    active_zoom_object = None

            elif event.type == pygame.MOUSEBUTTONDOWN and not solver_active:
                if active_zoom_object is not None:
                    if ACTION_BUTTON_RECT.collidepoint(event.pos):
                        perform_object_action(active_zoom_object)
                    elif BACK_BUTTON_RECT.collidepoint(event.pos):
                        active_zoom_object = None
                else:
                    object_name = get_object_at_position(event.pos)
                    if object_name is not None:
                        if object_name in ZOOMABLE_OBJECTS:
                            active_zoom_object = object_name
                        else:
                            perform_object_action(object_name)

        if solver_active:
            active_zoom_object = None
            now = pygame.time.get_ticks()
            if now - last_solver_step_time >= SOLVER_STEP_INTERVAL_MS:
                if solver_index < len(solver_path):
                    action = solver_path[solver_index]
                    log = engine.attempt_action(action.id)
                    solver_index += 1
                    last_solver_step_time = now
                    show_panel(
                        None,
                        f"AI: step {solver_index}/{len(solver_path)} - "
                        f"{action.id} (cost {log.cost})",
                    )
                    if debug_active:
                        refresh_debug_report()
                    if analysis_active:
                        refresh_analysis_report()
                else:
                    solver_active = False
                    show_panel(None, "AI Solver Mode finished.")

        if is_goal(engine.current_state):
            solver_active = False
            active_zoom_object = None
            show_panel(None, f"You escaped! Total cost: {engine.session.total_cost()}")

        screen.blit(background_image, (0, 0))
        if show_hotspots and active_zoom_object is None:
            draw_hotspot_debug_outlines(screen)

        if active_zoom_object is not None:
            action_id = get_next_action_id_for_object(
                active_zoom_object, engine.current_state, registry
            )
            button_text = action_id if action_id else "Nothing more to do"
            draw_zoom_view(
                screen, background_image, zoom_title_font, zoom_button_font,
                active_zoom_object,
                OBJECT_LABELS[active_zoom_object],
                OBJECT_RECTS[active_zoom_object],
                button_text, action_id is not None,
            )

        now = pygame.time.get_ticks()
        if now < panel_expires_at:
            if panel_object is not None:
                anchor = rect_center(OBJECT_RECTS[panel_object])
                title = OBJECT_LABELS[panel_object]
            else:
                anchor = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
                title = "AI Escape Room"
            draw_interaction_panel(
                screen, panel_title_font, panel_message_font,
                title, panel_message, anchor,
            )

        if solver_active:
            screen.blit(
                font.render("AI Solver Mode running...", True, SOLVER_MESSAGE_COLOR),
                (20, WINDOW_HEIGHT - 60),
            )
        screen.blit(
            hint_font.render(
                "S=Solver  D=Debug  A=Analysis  H=Hotspots  Esc=Back", True, (140, 130, 120)
            ),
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