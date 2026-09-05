"""
Tests for the real domain heuristic (PRD Section 14.4) and its
admissibility validation against UCS (PRD Section 14.7).

Validation strategy: rather than testing only the initial state, we
replay every documented route (PRD Section 12.4) to collect a set of
genuinely reachable intermediate states - including states along all
four routes - and check the heuristic against the EXACT remaining
cost (computed by UCS) at every one of them.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game.state import INITIAL_STATE
from game.puzzles import build_registry, is_goal
from ai.astar import AStarSearch
from ai.ucs import UniformCostSearch
from ai.heuristic import h_zero, calculate_heuristic


# The four documented complete routes from PRD Section 12.4, as
# sequences of action ids. Replaying these from INITIAL_STATE gives us
# a set of real, reachable intermediate states to test against -
# not just states we invented by hand.
ROUTES = [
    [  # Route 1: Clock First
        "inspect_clock", "solve_clock_puzzle", "inspect_clock_compartment",
        "enter_safe_code", "inspect_safe", "use_brass_key_on_cabinet",
        "inspect_cabinet", "use_exit_key_on_door", "move_to_exit",
    ],
    [  # Route 2: Painting First
        "inspect_painting", "remove_painting", "enter_safe_code",
        "inspect_safe", "use_brass_key_on_cabinet", "inspect_cabinet",
        "use_exit_key_on_door", "move_to_exit",
    ],
    [  # Route 3: Bookshelf First
        "search_bookshelf", "read_journal", "remove_painting",
        "enter_safe_code", "inspect_safe", "use_brass_key_on_cabinet",
        "inspect_cabinet", "use_exit_key_on_door", "move_to_exit",
    ],
    [  # Route 4: Mixed
        "inspect_clock", "inspect_painting", "remove_painting",
        "solve_clock_puzzle", "inspect_clock_compartment",
        "enter_safe_code", "inspect_safe", "use_brass_key_on_cabinet",
        "inspect_cabinet", "use_exit_key_on_door", "move_to_exit",
    ],
]


def collect_sample_states(registry):
    """Replay every documented route from INITIAL_STATE, collecting
    every intermediate state along the way (including INITIAL_STATE
    itself and each route's final goal state).
    """
    states = {INITIAL_STATE}
    for route in ROUTES:
        state = INITIAL_STATE
        for action_id in route:
            action = registry.get_action_by_id(action_id)
            assert action.preconditions(state), (
                f"Route replay broke at {action_id} - route list is "
                f"out of sync with game/puzzles.py"
            )
            state = action.effects(state)
            states.add(state)
    return states


def test_heuristic_is_never_negative():
    registry = build_registry()
    for state in collect_sample_states(registry):
        assert calculate_heuristic(state) >= 0


def test_heuristic_is_zero_at_goal_states():
    """A perfect (or at least non-overestimating) heuristic must
    report 0 remaining cost once the goal is already reached.
    """
    registry = build_registry()
    for state in collect_sample_states(registry):
        if is_goal(state):
            assert calculate_heuristic(state) == 0


def test_heuristic_admissible_against_ucs_across_sampled_states():
    """PRD Section 14.7: for each sampled reachable state, compute
    h(n) and the EXACT remaining cost (via UCS), then check
    h(n) <= exact cost. Prints the required experiment report
    (PRD Section 26.3 format).
    """
    registry = build_registry()
    sample_states = collect_sample_states(registry)

    violations = 0
    max_h = 0
    max_exact = 0

    for state in sample_states:
        h = calculate_heuristic(state)

        if is_goal(state):
            exact_cost = 0
        else:
            result = UniformCostSearch(state, is_goal, registry).search()
            assert result is not None, "sampled state must be solvable"
            _, exact_cost = result

        max_h = max(max_h, h)
        max_exact = max(max_exact, exact_cost)

        if h > exact_cost:
            violations += 1

    print(f"States tested: {len(sample_states)}")
    print(f"Violations: {violations}")
    print(f"Maximum heuristic value: {max_h}")
    print(f"Maximum exact remaining cost: {max_exact}")
    print(
        "Admissibility result: "
        f"{'PASS - no violations found' if violations == 0 else 'FAIL'}"
    )

    assert violations == 0


def test_astar_with_real_heuristic_matches_ucs_optimal_cost():
    """PRD AI-09 (extended): once we trust the heuristic, A* using it
    must still agree with UCS on optimal cost, from every sampled
    reachable state - not just the initial state.
    """
    registry = build_registry()
    for state in collect_sample_states(registry):
        if is_goal(state):
            continue

        astar_result = AStarSearch(
            state, is_goal, registry, calculate_heuristic
        ).search()
        ucs_result = UniformCostSearch(state, is_goal, registry).search()

        assert astar_result is not None
        assert ucs_result is not None

        _, astar_cost = astar_result
        _, ucs_cost = ucs_result

        assert astar_cost == ucs_cost


def test_real_heuristic_does_not_expand_more_nodes_than_h_zero():
    """PRD Section 26.2 (A* vs UCS experiment): a stronger admissible
    heuristic should never require exploring MORE of the state space
    than the h_zero baseline, from the same start state. This is what
    "the heuristic is actually helping" looks like in practice.
    """
    registry = build_registry()

    search_h_zero = AStarSearch(INITIAL_STATE, is_goal, registry, h_zero)
    search_h_zero.search()
    nodes_h_zero = search_h_zero.get_stats()["nodes_expanded"]

    search_real = AStarSearch(
        INITIAL_STATE, is_goal, registry, calculate_heuristic
    )
    search_real.search()
    nodes_real = search_real.get_stats()["nodes_expanded"]

    print(f"Nodes expanded with h_zero: {nodes_h_zero}")
    print(f"Nodes expanded with real heuristic: {nodes_real}")

    assert nodes_real <= nodes_h_zero