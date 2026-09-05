"""
game/actions.py

Defines the Action model and the ActionRegistry that holds all
actions available in the game.

Every AI-searchable action has:
    - a unique id
    - a human-readable name
    - a precondition (GameState -> bool): is this action currently legal?
    - an effect (GameState -> GameState): what state results from doing it?
    - a cost (int): how expensive is this action, for A*/UCS?
    - a category: used to decide if it's searchable by the AI or not.

See PRD Section 11.
"""

from dataclasses import dataclass, field
from typing import Callable, List, Tuple

from game.state import GameState


@dataclass(frozen=True)
class Action:
    id: str
    name: str
    description: str
    preconditions: Callable[[GameState], bool]
    effects: Callable[[GameState], GameState]
    cost: int
    category: str
    searchable: bool = True


class ActionRegistry:
    """Holds every Action definition in the game and allows lookup."""

    def __init__(self) -> None:
        self._actions: List[Action] = []

    def register(self, action: Action) -> None:
        """Add a new action to the registry.

        Raises an error if an action with this id already exists,
        since ids must be unique.
        """
        if any(a.id == action.id for a in self._actions):
            raise ValueError(f"Action id '{action.id}' is already registered.")
        self._actions.append(action)

    def get_all_actions(self) -> Tuple[Action, ...]:
        """Return every registered action (searchable or not)."""
        return tuple(self._actions)

    def get_searchable_actions(self) -> Tuple[Action, ...]:
        """Return only the actions the AI is allowed to search over.

        Mistake/wasteful actions are excluded here even if registered,
        per PRD Section 11.3 - the AI never searches over them.
        """
        return tuple(a for a in self._actions if a.searchable)

    def get_action_by_id(self, action_id: str) -> Action:
        for a in self._actions:
            if a.id == action_id:
                return a
        raise KeyError(f"No action registered with id '{action_id}'.")


def get_successors(state: GameState, registry: ActionRegistry):
    """Return every (next_state, action) pair reachable from `state`
    using the registry's searchable actions.

    An action only produces a successor if:
      1. its precondition holds in `state`, AND
      2. applying its effect actually changes the state
         (an action that would produce an identical state is skipped -
          it can't be a useful part of any optimal path).
    """
    successors = []
    for action in registry.get_searchable_actions():
        if action.preconditions(state):
            next_state = action.effects(state)
            if next_state != state:
                successors.append((next_state, action))
    return successors