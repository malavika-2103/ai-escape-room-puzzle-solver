"""
game/state.py

GameState represents the complete configuration of the game world
at a single moment in time.

GameState must NEVER contain:
- search metadata (g_score, f_score, parent pointers, open/closed sets)
- player history (action log, timestamps, mistakes)

Those belong to the search algorithm and the analysis system,
not to the world itself. See PRD Section 10.
"""

from dataclasses import dataclass
from typing import FrozenSet, Optional, Tuple


@dataclass(frozen=True)
class GameState:
    location: str
    inventory: FrozenSet[str]
    discovered_clues: FrozenSet[str]
    solved_puzzles: FrozenSet[str]
    unlocked_objects: FrozenSet[str]
    known_facts: FrozenSet[Tuple[str, str]]

    def get_fact(self, key: str) -> Optional[str]:
        """Look up the value of a known fact by its key.

        Returns None if the key has not been discovered yet.
        """
        for k, v in self.known_facts:
            if k == key:
                return v
        return None

    def with_fact(self, key: str, value: str) -> "GameState":
        """Return a NEW GameState with this fact set (or replaced).

        The original GameState is left completely unchanged, because
        GameState is immutable. This is how we "update" the world:
        by creating a new snapshot, never by mutating an old one.
        """
        facts_without_key = frozenset(
            (k, v) for k, v in self.known_facts if k != key
        )
        return GameState(
            location=self.location,
            inventory=self.inventory,
            discovered_clues=self.discovered_clues,
            solved_puzzles=self.solved_puzzles,
            unlocked_objects=self.unlocked_objects,
            known_facts=facts_without_key | {(key, value)},
        )


# The state the player begins in: empty study, nothing discovered yet.
# See PRD Appendix A.
INITIAL_STATE = GameState(
    location="study",
    inventory=frozenset(),
    discovered_clues=frozenset(),
    solved_puzzles=frozenset(),
    unlocked_objects=frozenset(),
    known_facts=frozenset(),
)