"""
ai/astar.py

A* search, implemented from scratch, over the escape room's
GameState / Action model.

This file has ZERO dependency on Pygame - it only needs GameState,
ActionRegistry, and a heuristic function. It must be fully testable
on its own, per PRD Section 28.2.

Search metadata (g_score, f_score, parent pointers, open/closed sets)
lives entirely inside this class - never inside GameState itself.
See PRD Section 15.
"""

import heapq
import time
from itertools import count
from typing import Callable, Dict, List, Optional, Tuple

from game.state import GameState
from game.actions import ActionRegistry, Action, get_successors


class AStarSearch:
    def __init__(
        self,
        start_state: GameState,
        goal_test: Callable[[GameState], bool],
        action_registry: ActionRegistry,
        heuristic: Callable[[GameState], int],
    ) -> None:
        self.start_state = start_state
        self.goal_test = goal_test
        self.action_registry = action_registry
        self.heuristic = heuristic

        # --- Search metadata: lives here, NEVER inside GameState ---
        self.g_score: Dict[GameState, int] = {start_state: 0}
        self.f_score: Dict[GameState, int] = {start_state: heuristic(start_state)}
        self.parent: Dict[GameState, Tuple[GameState, Action]] = {}
        self.open_heap: List[tuple] = []
        self.counter = count()
        heapq.heappush(
            self.open_heap,
            (self.f_score[start_state], 0, next(self.counter), start_state),
        )
        self.closed_set: set = set()

        # --- Search statistics ---
        self.nodes_generated = 0
        self.nodes_expanded = 0
        self.max_frontier_size = 1
        self.search_time_ms = 0.0

    def search(self) -> Optional[Tuple[List[Action], int]]:
        """Run A*. Returns (action_path, optimal_cost), or None if unsolvable."""
        start_time = time.perf_counter()

        while self.open_heap:
            current_f, current_g, _, current = heapq.heappop(self.open_heap)

            # Skip stale heap entries - g_score may have improved since
            # this particular entry was pushed.
            if current_g != self.g_score.get(current):
                continue
            if current in self.closed_set:
                continue

            self.nodes_expanded += 1

            if self.goal_test(current):
                self.search_time_ms = (time.perf_counter() - start_time) * 1000
                return self._reconstruct_path(current)

            self.closed_set.add(current)

            successors = get_successors(current, self.action_registry)
            self.nodes_generated += len(successors)

            for next_state, action in successors:
                tentative_g = self.g_score[current] + action.cost

                if tentative_g < self.g_score.get(next_state, float("inf")):
                    self.g_score[next_state] = tentative_g
                    new_f = tentative_g + self.heuristic(next_state)
                    self.f_score[next_state] = new_f
                    self.parent[next_state] = (current, action)
                    # Reopen if this state was previously closed with a
                    # worse g - a cheaper path was just found.
                    self.closed_set.discard(next_state)
                    heapq.heappush(
                        self.open_heap,
                        (new_f, tentative_g, next(self.counter), next_state),
                    )

            self.max_frontier_size = max(self.max_frontier_size, len(self.open_heap))

        self.search_time_ms = (time.perf_counter() - start_time) * 1000
        return None  # No solution exists from this start state.

    def _reconstruct_path(self, goal_state: GameState) -> Tuple[List[Action], int]:
        actions: List[Action] = []
        current = goal_state
        while current in self.parent:
            previous, action = self.parent[current]
            actions.append(action)
            current = previous
        actions.reverse()
        return actions, self.g_score[goal_state]
    def get_stats(self) -> dict:
        return {
            "nodes_generated": self.nodes_generated,
            "nodes_expanded": self.nodes_expanded,
            "max_frontier_size": self.max_frontier_size,
            "search_time_ms": self.search_time_ms,
            "open_set_size": len(self.open_heap),
            "closed_set_size": len(self.closed_set),
        }