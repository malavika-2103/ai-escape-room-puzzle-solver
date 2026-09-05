"""
Reachability and solution enumeration (PRD Section 25.3-25.4).

Reuses game.actions.get_successors - the same successor-generation
function used by the player engine and by A*/UCS - so reachability
analysis can never disagree with what counts as a valid transition
anywhere else in the project.
"""

from collections import deque

from game.actions import get_successors


def compute_reachable_states(initial_state, action_registry):
    """Breadth-first search over the full reachable state space.

    Returns the set of every distinct GameState reachable via any
    sequence of searchable actions from initial_state (including
    initial_state itself). This answers "how big is the state space?"
    - PRD Section 25.3, item 92.
    """
    visited = {initial_state}
    queue = deque([initial_state])

    while queue:
        current = queue.popleft()
        for next_state, _action in get_successors(current, action_registry):
            if next_state not in visited:
                visited.add(next_state)
                queue.append(next_state)

    return visited


def enumerate_solutions(initial_state, goal_test, action_registry, max_solutions=10):
    """PRD Section 25.4: bounded depth-first enumeration of distinct
    complete solution paths.

    path_states tracks visited states only within the CURRENT path,
    not globally - so different paths are free to pass through the
    same intermediate state without being treated as duplicates of
    each other.
    """
    solutions = []

    def dfs(state, path, path_states):
        if len(solutions) >= max_solutions:
            return
        if goal_test(state):
            solutions.append(tuple(action.id for action in path))
            return
        for next_state, action in get_successors(state, action_registry):
            if next_state in path_states:
                continue
            dfs(next_state, path + [action], path_states | {next_state})

    dfs(initial_state, [], {initial_state})
    return solutions


def validate_reachability(initial_state, goal_test, action_registry, max_solutions=10):
    """Produces the reachability report required by PRD Section 25.3:
    whether the goal is reachable, how many unique states exist, how
    many distinct solution paths were found (up to the limit), and
    how many opening branches are available from the initial state.
    """
    reachable_states = compute_reachable_states(initial_state, action_registry)
    goal_reachable = any(goal_test(state) for state in reachable_states)
    solutions = enumerate_solutions(
        initial_state, goal_test, action_registry, max_solutions
    )
    opening_branches = get_successors(initial_state, action_registry)

    return {
        "goal_reachable": goal_reachable,
        "unique_reachable_states": len(reachable_states),
        "distinct_solution_paths": solutions,
        "opening_branch_count": len(opening_branches),
    }