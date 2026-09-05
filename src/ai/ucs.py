"""
Uniform Cost Search (UCS).

UCS explores the state space strictly in order of exact accumulated
cost g(n), with no estimate of remaining cost.

Mathematically, UCS is just A* with h(n) = 0 for every state. Rather
than writing a second search algorithm from scratch (which would risk
subtle behavioral differences from A*), we reuse the already-tested
AStarSearch class and plug in a heuristic that always returns 0.
"""

from ai.astar import AStarSearch


class UniformCostSearch:
    def __init__(self, start_state, goal_test, action_registry):
        self.searcher = AStarSearch(
            start_state=start_state,
            goal_test=goal_test,
            action_registry=action_registry,
            heuristic=lambda state: 0,
        )

    def search(self):
        return self.searcher.search()

    def get_stats(self):
        return self.searcher.get_stats()