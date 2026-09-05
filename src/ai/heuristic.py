"""
Heuristic functions for A* search.

h_zero is the guaranteed-safe baseline (trivially admissible; reduces
A* to UCS). calculate_heuristic is the real domain heuristic from
PRD Section 14.4 - it is validated against UCS in
tests/test_heuristic.py before being trusted anywhere else.
"""


def h_zero(state):
    """The trivial heuristic: always estimates 0 remaining cost.

    Always admissible (never overestimates), but gives A* no useful
    guidance - with this heuristic, A* behaves identically to UCS.
    """
    return 0


def calculate_heuristic(state):
    """PRD Section 14.4: a safe, non-trivial admissible heuristic.

    Combines four independent lower bounds on the remaining cost using
    max() (never sum()), to avoid double-counting requirements that a
    single action can satisfy together. Each lower bound represents
    one unavoidable future requirement, so none of them can
    individually overestimate the true remaining cost - and the max
    of several admissible lower bounds is itself still admissible.
    """
    lower_bounds = []

    # The exit must eventually be unlocked.
    lower_bounds.append(
        1 if "exit" not in state.unlocked_objects else 0
    )

    # The player must eventually be standing at the exit.
    lower_bounds.append(
        1 if state.location != "exit" else 0
    )

    # The exit key must eventually be used, unless the exit is
    # already unlocked.
    lower_bounds.append(
        1
        if (
            "exit_key" not in state.inventory
            and "exit" not in state.unlocked_objects
        )
        else 0
    )

    # The brass key must eventually be used to unlock the cabinet,
    # unless the cabinet is already unlocked.
    lower_bounds.append(
        1
        if (
            "brass_key" not in state.inventory
            and "cabinet" not in state.unlocked_objects
        )
        else 0
    )

    return max(lower_bounds)