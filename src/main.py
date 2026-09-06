"""
main.py

Entry point for the AI Escape Room Puzzle Solver.

Step 15: draws the real study room and connects mouse clicks to real
GameEngine actions. Clicking an object attempts its current "next"
action (per ui/room_view.py) through the SAME engine AI Solver Mode
will use later.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

import pygame

from game.puzzles import build_registry, is_goal
from game.engine import GameEngine
from ui.room_view import draw_room, get_object_at_position, get_next_action_id_for_object

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640
BACKGROUND_COLOR = (25, 20, 30)
FRAMES_PER_SECOND = 60
MESSAGE_COLOR = (255, 220, 150)


def main() -> None:
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AI Escape Room Puzzle Solver")
    font = pygame.font.SysFont(None, 22)
    message_font = pygame.font.SysFont(None, 28)

    registry = build_registry()
    engine = GameEngine(registry)

    clock = pygame.time.Clock()
    running = True
    message = "Click an object to interact with it."

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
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

        if is_goal(engine.current_state):
            message = f"You escaped! Total cost: {engine.session.total_cost()}"

        screen.fill(BACKGROUND_COLOR)
        draw_room(screen, font, engine.current_state, registry)

        message_surface = message_font.render(message, True, MESSAGE_COLOR)
        screen.blit(message_surface, (20, WINDOW_HEIGHT - 40))

        pygame.display.flip()
        clock.tick(FRAMES_PER_SECOND)

    pygame.quit()


if __name__ == "__main__":
    main()