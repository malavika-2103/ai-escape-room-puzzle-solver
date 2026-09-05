"""
ai/heuristic.py

Heuristic functions used by A*.

We start with the guaranteed-safe baseline h(n) = 0, which makes A*
behave identically to UCS (PRD Section 14.3). This is intentionally
the ONLY heuristic used in this step - once A* itself is proven
correct against this baseline, Step 8 will introduce and validate a
stronger domain-specific heuristic (PRD Section 14.4).
"""

from game.state import GameState


def h_zero(state: GameState) -> int:
    """The guaranteed-admissible zero heuristic. Always safe."""
    return 0