"""
analysis/comparison.py

Compares a player's actual PlayerSession against the AI's optimal
solution from the SAME starting state (PRD Section 20.1). Produces
the metrics required by PRD Sections 20-21: efficiency, cost gap,
action gap, and a full player-vs-AI metrics report.

This module never modifies GameState or PlayerSession - it only
reads them and runs a fresh A* search to get the AI's reference
solution.
"""

from dataclasses import dataclass
from typing import Optional

from game.state import GameState
from game.actions import ActionRegistry
from game.puzzles import is_goal
from ai.astar import AStarSearch
from ai.heuristic import calculate_heuristic
from analysis.logger import PlayerSession


@dataclass(frozen=True)
class ComparisonReport:
    """A snapshot comparing one PlayerSession to the AI's optimal
    solution from the same starting state.
    """
    player_completed: bool
    player_action_count: int
    player_cost: int
    player_mistake_count: int
    player_revisit_count: int

    ai_optimal_cost: Optional[int]
    ai_action_count: Optional[int]

    efficiency_percent: Optional[float]
    cost_gap: Optional[int]
    action_gap: Optional[int]


def compare_player_to_ai(
    session: PlayerSession,
    start_state: GameState,
    registry: ActionRegistry,
) -> ComparisonReport:
    """Build a ComparisonReport for `session`, using A* to compute the
    AI's optimal solution from `start_state` - the SAME state the
    player's session actually began at (PRD Section 20.1), not
    necessarily INITIAL_STATE.
    """
    player_completed = is_goal(session.current_state)
    player_action_count = len(session.logs)
    player_cost = session.total_cost()
    player_mistake_count = session.mistake_count()
    player_revisit_count = session.revisit_count()

    search = AStarSearch(start_state, is_goal, registry, calculate_heuristic)
    result = search.search()

    if result is None:
        # No solution exists from this starting state at all - can't
        # meaningfully compare. This should be rare/impossible for a
        # solvable room, but we handle it rather than crash.
        return ComparisonReport(
            player_completed=player_completed,
            player_action_count=player_action_count,
            player_cost=player_cost,
            player_mistake_count=player_mistake_count,
            player_revisit_count=player_revisit_count,
            ai_optimal_cost=None,
            ai_action_count=None,
            efficiency_percent=None,
            cost_gap=None,
            action_gap=None,
        )

    ai_path, ai_optimal_cost = result
    ai_action_count = len(ai_path)

    if not player_completed or player_cost == 0:
        # PRD Section 13.5: don't force an efficiency percentage for
        # an incomplete run - report the AI's numbers but leave the
        # comparison fields empty.
        return ComparisonReport(
            player_completed=player_completed,
            player_action_count=player_action_count,
            player_cost=player_cost,
            player_mistake_count=player_mistake_count,
            player_revisit_count=player_revisit_count,
            ai_optimal_cost=ai_optimal_cost,
            ai_action_count=ai_action_count,
            efficiency_percent=None,
            cost_gap=None,
            action_gap=None,
        )

    efficiency_percent = (ai_optimal_cost / player_cost) * 100
    cost_gap = player_cost - ai_optimal_cost
    action_gap = player_action_count - ai_action_count

    return ComparisonReport(
        player_completed=player_completed,
        player_action_count=player_action_count,
        player_cost=player_cost,
        player_mistake_count=player_mistake_count,
        player_revisit_count=player_revisit_count,
        ai_optimal_cost=ai_optimal_cost,
        ai_action_count=ai_action_count,
        efficiency_percent=efficiency_percent,
        cost_gap=cost_gap,
        action_gap=action_gap,
    )


def print_comparison_report(report: ComparisonReport) -> None:
    """Print a human-readable version of a ComparisonReport, matching
    the table shape described in PRD Section 21.1.
    """
    print("=== Player vs AI Comparison ===")
    print(f"Player completed: {report.player_completed}")
    print(f"Player actions:   {report.player_action_count}")
    print(f"Player cost:      {report.player_cost}")
    print(f"Player mistakes:  {report.player_mistake_count}")
    print(f"Player revisits:  {report.player_revisit_count}")
    print(f"AI optimal cost:  {report.ai_optimal_cost}")
    print(f"AI action count:  {report.ai_action_count}")

    if report.efficiency_percent is None:
        print("Efficiency:       N/A (run incomplete or no valid comparison)")
    else:
        print(f"Efficiency:       {report.efficiency_percent:.1f}%")
        print(f"Cost gap:         {report.cost_gap}")
        print(f"Action gap:       {report.action_gap}")