"""
ai/counterfactual.py

Counterfactual analysis (PRD Section 18): at a decision state,
evaluates what WOULD happen if a different valid action were taken
instead, by actually running A* from each hypothetical resulting
state - never guessed or estimated.

Scope note (PRD 18.3): meant for selected meaningful decision points
(e.g. the initial branch choice), not after every single action.
"""

from typing import Any, Callable, Dict, List

from game.state import GameState
from game.actions import Action, ActionRegistry
from ai.astar import AStarSearch
from ai.heuristic import calculate_heuristic


class CounterfactualAnalyzer:
    def __init__(
        self,
        action_registry: ActionRegistry,
        goal_test: Callable[[GameState], bool],
        heuristic: Callable[[GameState], int],
    ) -> None:
        self.action_registry = action_registry
        self.goal_test = goal_test
        self.heuristic = heuristic

    def analyze(
        self, state: GameState, candidate_actions: List[Action]
    ) -> List[Dict[str, Any]]:
        """For each candidate action valid in `state`, compute the
        immediate cost, the optimal remaining cost after taking it,
        and their sum (the "total option cost").

        Actions whose precondition fails, or whose effect produces no
        real change, are skipped - there is nothing meaningful to
        compare for an action that can't actually be taken.
        """
        results: List[Dict[str, Any]] = []

        for action in candidate_actions:
            if not action.preconditions(state):
                continue
            next_state = action.effects(state)
            if next_state == state:
                continue

            search = AStarSearch(
                next_state, self.goal_test, self.action_registry, self.heuristic
            )
            result = search.search()
            if result is None:
                continue

            continuation, remaining_cost = result
            results.append(
                {
                    "action": action.id,
                    "immediate_cost": action.cost,
                    "remaining_cost": remaining_cost,
                    "total_option_cost": action.cost + remaining_cost,
                    "continuation": continuation,
                }
            )

        return results


def analyze_initial_branch_choice(
    registry: ActionRegistry,
    heuristic: Callable[[GameState], int] = calculate_heuristic,
) -> List[Dict[str, Any]]:
    """Convenience helper for PRD 18.3's required decision point #1:
    the initial branch choice (clock vs. painting vs. bookshelf).

    Uses every searchable action as the candidate set, since at
    INITIAL_STATE only the three opening actions will actually be
    valid - everything else is naturally filtered out by analyze().
    """
    from game.state import INITIAL_STATE
    from game.puzzles import is_goal

    analyzer = CounterfactualAnalyzer(registry, is_goal, heuristic)
    return analyzer.analyze(INITIAL_STATE, list(registry.get_searchable_actions()))