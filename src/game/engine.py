"""
game/engine.py

The Game Engine: the SINGLE place both a future player-facing UI and
AI Solver Mode go through to apply actions to the game world.

This exists specifically so there is only ONE transition path - never
"game logic for the player" and separately "game logic for the AI"
(PRD Section 16). Both the player (via attempt_action) and AI Solver
Mode (a later step) call through this same engine, which internally
uses the exact same Action.preconditions/Action.effects (via
PlayerSession.log_action) already proven correct in Steps 4-11.

This module has ZERO dependency on Pygame.
"""

from typing import List

from game.state import GameState, INITIAL_STATE
from game.actions import Action, ActionRegistry
from analysis.logger import PlayerSession, ActionLog


class GameEngine:
    def __init__(
        self,
        registry: ActionRegistry,
        start_state: GameState = INITIAL_STATE,
    ) -> None:
        self.registry = registry
        self.start_state = start_state
        self.session = PlayerSession(start_state)

    @property
    def current_state(self) -> GameState:
        return self.session.current_state

    def get_available_actions(self) -> List[Action]:
        """Every action (searchable or not) whose precondition currently
        holds - i.e. "things you could legally attempt right now."

        Deliberately not restricted to AI-searchable actions only: a
        player could legally attempt a non-searchable action (e.g. a
        future mistake action) even though the AI would never choose
        to search over it.
        """
        return [
            action
            for action in self.registry.get_all_actions()
            if action.preconditions(self.current_state)
        ]

    def attempt_action(self, action_id: str) -> ActionLog:
        """Attempt to perform the action with this id, through the
        session's own logging/transition logic.

        Raises KeyError if `action_id` doesn't exist in the registry
        at all (a genuine UI/programming error, e.g. a typo'd id) -
        this is different from a precondition failure, which is NOT
        an error and is instead logged as an invalid attempt
        (is_valid=False) per PRD Section 19.6.
        """
        action = self.registry.get_action_by_id(action_id)
        return self.session.log_action(action)

    def reset(self, start_state: GameState = INITIAL_STATE) -> None:
        """Begin a brand new PlayerSession from `start_state`. Used to
        restart the room, or to let AI Solver Mode replay a solution
        from a specific state without disturbing the player's own
        session elsewhere.
        """
        self.start_state = start_state
        self.session = PlayerSession(start_state)