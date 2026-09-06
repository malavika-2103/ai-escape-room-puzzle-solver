"""
main.py

Entry point for the AI Escape Room Puzzle Solver.

This step (14) only proves the basic Pygame skeleton works: an empty
window, a game loop, and a clean way to quit. Actual room content
(the study, objects, puzzles) is drawn in later steps, on top of this
exact same loop structure.
"""

import pygame

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640
BACKGROUND_COLOR = (25, 20, 30)  # a dark, muted "study at night" tone
FRAMES_PER_SECOND = 60


def main() -> None:
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AI Escape Room Puzzle Solver")

    clock = pygame.time.Clock()
    running = True

    while running:
        # 1. Handle input/events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # 2. Update game state (nothing to update yet - Step 15+)

        # 3. Draw the current frame
        screen.fill(BACKGROUND_COLOR)
        pygame.display.flip()

        # Cap the loop at FRAMES_PER_SECOND iterations per second.
        clock.tick(FRAMES_PER_SECOND)

    pygame.quit()


if __name__ == "__main__":
    main()