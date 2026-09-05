"""
Player action logging (PRD Section 19).

Player history (ActionLog entries, visited states, mistakes,
revisits) is analysis data - it is never stored inside GameState
(PRD Section 10.1), and it is never used to influence AI search
(game/actions.py's get_successors only ever sees the action
registry directly).
"""

from dataclasses import dataclass
from typing import Optional, Tuple

from game.state import GameState

# Effect tags describe WHAT KIND of progress an action represents
# (PRD Section 19.5), derived from the action's existing category
# (PRD Section 11.3) rather than duplicated by hand per action.
CATEGORY_TO_EFFECT_TAGS = {
    "discovery": ("discovery",),
    "acquisition": ("acquisition",),
    "puzzle": ("puzzle_solution",),
    "movement": ("movement",),
    "unlock": ("unlock",),
    "interaction": ("state_change",),
}

# PRD Section 19.4: mistake classification depends only on category,
# not on whether the action actually changed anything.
MISTAKE_CATEGORIES = {"mistake", "wasteful"}


@dataclass
class ActionLog:
    action_id: str
    action_name: str
    timestamp_ms: int
    state_before: GameState
    state_after: GameState
    cost: int
    is_valid: bool
    is_advanced: bool
    is_mistake: bool
    is_revisit: bool
    effect_tags: Tuple[str, ...]
    category: str
    note: Optional[str] = None


class PlayerSession:
    """Tracks one player's playthrough as a sequence of ActionLog
    entries, kept entirely separate from GameState and from AI
    search metadata.
    """

    def __init__(self, initial_state: GameState):
        self.current_state = initial_state
        self.visited_states = {initial_state}
        self.logs = []
        self._next_timestamp_ms = 0

    def log_action(self, action, note=None, timestamp_ms=None):
        """Attempt `action` from the current state and record what
        happened - whether or not the action's precondition actually
        held.
        """
        if timestamp_ms is None:
            timestamp_ms = self._next_timestamp_ms
            self._next_timestamp_ms += 1000  # simple placeholder ticks

        state_before = self.current_state
        is_valid = action.preconditions(state_before)

        if is_valid:
            state_after = action.effects(state_before)
            cost = action.cost
        else:
            # PRD Section 19.6: invalid attempts leave state
            # unchanged and are logged with cost 0. They are never
            # inserted into the AI search space.
            state_after = state_before
            cost = 0

        is_revisit = is_valid and state_after in self.visited_states
        is_mistake = action.category in MISTAKE_CATEGORIES
        is_advanced = (
            is_valid
            and not is_mistake
            and not is_revisit
            and state_after != state_before
        )
        effect_tags = CATEGORY_TO_EFFECT_TAGS.get(action.category, ())

        log = ActionLog(
            action_id=action.id,
            action_name=action.name,
            timestamp_ms=timestamp_ms,
            state_before=state_before,
            state_after=state_after,
            cost=cost,
            is_valid=is_valid,
            is_advanced=is_advanced,
            is_mistake=is_mistake,
            is_revisit=is_revisit,
            effect_tags=effect_tags,
            category=action.category,
            note=note,
        )

        self.logs.append(log)
        self.visited_states.add(state_after)
        self.current_state = state_after
        return log

    def total_cost(self):
        return sum(log.cost for log in self.logs)

    def mistake_count(self):
        return sum(1 for log in self.logs if log.is_mistake)

    def revisit_count(self):
        return sum(1 for log in self.logs if log.is_revisit)