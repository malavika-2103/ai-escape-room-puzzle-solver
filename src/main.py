"""
main.py

Entry point for the AI Escape Room Puzzle Solver.

Step 16: adds AI Solver Mode. Press S at any time to have the AI take
over from wherever the game currently is, and animate its optimal
solution one action at a time - through the exact same GameEngine the
player uses. Press S again (or click) to hand control back manually.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

import pygame

from game.puzzles import build_registry, is_goal
from game.engine import GameEngine
from ui.room_view import draw_room, get_object_at_position, get_next_action_id_for_object
from ai.solver import get_solver_path

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640
BACKGROUND_COLOR = (25, 20, 30)
FRAMES_PER_SECOND = 60
MESSAGE_COLOR = (255, 220, 150)
SOLVER_MESSAGE_COLOR = (150, 220, 255)
SOLVER_STEP_INTERVAL_MS = 700  # time between each animated AI action


def main() -> None:
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AI Escape Room Puzzle Solver")
    font = pygame.font.SysFont(None, 22)
    message_font = pygame.font.SysFont(None, 28)
    hint_font = pygame.font.SysFont(None, 20)

    registry = build_registry()
    engine = GameEngine(registry)

    clock = pygame.time.Clock()
    running = True
    message = "Click an object, or press S for AI Solver Mode."

    solver_active = False
    solver_path = []
    solver_index = 0
    last_solver_step_time = 0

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
                            message = (
                                f"AI Solver Mode: computed {len(path)}-action "
                                f"optimal solution. Running..."
                            )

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
                        else:
                            message = f"Can't do that yet: {action_id}"

        # --- Solver Mode animation step ---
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
                else:
                    solver_active = False
                    message = "AI Solver Mode finished."

        if is_goal(engine.current_state):
            solver_active = False
            message = f"You escaped! Total cost: {engine.session.total_cost()}"

        screen.fill(BACKGROUND_COLOR)
        draw_room(screen, font, engine.current_state, registry)

        color = SOLVER_MESSAGE_COLOR if solver_active else MESSAGE_COLOR
        message_surface = message_font.render(message, True, color)
        screen.blit(message_surface, (20, WINDOW_HEIGHT - 60))

        hint_surface = hint_font.render(
            "Press S to toggle AI Solver Mode", True, (140, 130, 120)
        )
        screen.blit(hint_surface, (20, WINDOW_HEIGHT - 30))

        pygame.display.flip()
        clock.tick(FRAMES_PER_SECOND)

    pygame.quit()


if __name__ == "__main__":
    main()