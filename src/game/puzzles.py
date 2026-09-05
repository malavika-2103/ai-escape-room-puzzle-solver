"""
game/puzzles.py

Defines the actual escape room puzzle content: every concrete Action
in the game (clock, painting, bookshelf, safe, cabinet, exit), wired
together exactly as specified in PRD Section 12 (Puzzle Graph and
Branching) and Appendix C/D.

This turns the general-purpose Action/ActionRegistry mechanism
(built in Step 4) into the actual escape room.
"""

from game.state import GameState
from game.actions import Action, ActionRegistry


# ---------------------------------------------------------------------------
# Branch A: Clock
# ---------------------------------------------------------------------------

def _inspect_clock_pre(state: GameState) -> bool:
    return state.get_fact("clock_time") is None


def _inspect_clock_effect(state: GameState) -> GameState:
    new_state = state.with_fact("clock_time", "3:45")
    return GameState(
        location=new_state.location,
        inventory=new_state.inventory,
        discovered_clues=new_state.discovered_clues | {"clock_time"},
        solved_puzzles=new_state.solved_puzzles,
        unlocked_objects=new_state.unlocked_objects,
        known_facts=new_state.known_facts,
    )


def make_inspect_clock() -> Action:
    return Action(
        id="inspect_clock",
        name="Inspect the grandfather clock",
        description="Look closely at the clock face and hands.",
        preconditions=_inspect_clock_pre,
        effects=_inspect_clock_effect,
        cost=1,
        category="discovery",
    )


def _solve_clock_puzzle_pre(state: GameState) -> bool:
    return (
        state.get_fact("clock_time") is not None
        and "clock_puzzle" not in state.solved_puzzles
    )


def _solve_clock_puzzle_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory,
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles | {"clock_puzzle"},
        unlocked_objects=state.unlocked_objects | {"clock_compartment"},
        known_facts=state.known_facts,
    )


def make_solve_clock_puzzle() -> Action:
    return Action(
        id="solve_clock_puzzle",
        name="Solve the clock puzzle",
        description="Set the clock hands to the discovered time to unlock its compartment.",
        preconditions=_solve_clock_puzzle_pre,
        effects=_solve_clock_puzzle_effect,
        cost=2,
        category="puzzle",
    )


def _inspect_clock_compartment_pre(state: GameState) -> bool:
    return (
        "clock_compartment" in state.unlocked_objects
        and "clock_compartment_inspected" not in state.discovered_clues
    )


def _inspect_clock_compartment_effect(state: GameState) -> GameState:
    # Only set safe_code if it isn't already known from another branch -
    # with_fact would overwrite with the same value anyway (1888 either
    # way), but this keeps intent explicit.
    new_state = state
    if state.get_fact("safe_code") is None:
        new_state = state.with_fact("safe_code", "1888")

    return GameState(
        location=new_state.location,
        inventory=new_state.inventory,
        discovered_clues=(
            new_state.discovered_clues
            | {"safe_code", "clock_compartment_inspected"}
        ),
        solved_puzzles=new_state.solved_puzzles,
        unlocked_objects=new_state.unlocked_objects | {"safe"},
        known_facts=new_state.known_facts,
    )


def make_inspect_clock_compartment() -> Action:
    return Action(
        id="inspect_clock_compartment",
        name="Inspect the clock compartment",
        description="Open the unlocked compartment: find the safe code and reveal the safe.",
        preconditions=_inspect_clock_compartment_pre,
        effects=_inspect_clock_compartment_effect,
        cost=1,
        category="discovery",
    )


# ---------------------------------------------------------------------------
# Branch B: Painting
# ---------------------------------------------------------------------------

def _inspect_painting_pre(state: GameState) -> bool:
    return state.get_fact("portrait_year") is None


def _inspect_painting_effect(state: GameState) -> GameState:
    new_state = state.with_fact("portrait_year", "1888")
    return GameState(
        location=new_state.location,
        inventory=new_state.inventory,
        discovered_clues=new_state.discovered_clues | {"portrait_year"},
        solved_puzzles=new_state.solved_puzzles,
        unlocked_objects=new_state.unlocked_objects,
        known_facts=new_state.known_facts,
    )


def make_inspect_painting() -> Action:
    return Action(
        id="inspect_painting",
        name="Inspect the painting",
        description="Look closely at the portrait for any inscriptions.",
        preconditions=_inspect_painting_pre,
        effects=_inspect_painting_effect,
        cost=1,
        category="discovery",
    )


def _remove_painting_pre(state: GameState) -> bool:
    knows_something_useful = (
        state.get_fact("portrait_year") is not None
        or state.get_fact("safe_code") is not None
    )
    return knows_something_useful and "safe" not in state.unlocked_objects


def _remove_painting_effect(state: GameState) -> GameState:
    # The portrait year IS the safe code (PRD 12.2). But if we already
    # learned the code from the journal instead, don't overwrite it.
    new_known_facts = state.known_facts
    new_discovered = state.discovered_clues
    if state.get_fact("safe_code") is None and state.get_fact("portrait_year") is not None:
        temp = state.with_fact("safe_code", state.get_fact("portrait_year"))
        new_known_facts = temp.known_facts
        new_discovered = new_discovered | {"safe_code"}

    return GameState(
        location=state.location,
        inventory=state.inventory,
        discovered_clues=new_discovered,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects | {"safe"},
        known_facts=new_known_facts,
    )


def make_remove_painting() -> Action:
    return Action(
        id="remove_painting",
        name="Remove the painting",
        description="Take the painting off the wall to reveal the safe behind it.",
        preconditions=_remove_painting_pre,
        effects=_remove_painting_effect,
        cost=1,
        category="interaction",
    )


# ---------------------------------------------------------------------------
# Branch C: Bookshelf
# ---------------------------------------------------------------------------

def _search_bookshelf_pre(state: GameState) -> bool:
    return "journal" not in state.discovered_clues


def _search_bookshelf_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory,
        discovered_clues=state.discovered_clues | {"journal"},
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects,
        known_facts=state.known_facts,
    )


def make_search_bookshelf() -> Action:
    return Action(
        id="search_bookshelf",
        name="Search the bookshelf",
        description="Search the shelves for anything hidden among the books.",
        preconditions=_search_bookshelf_pre,
        effects=_search_bookshelf_effect,
        cost=1,
        category="discovery",
    )


def _read_journal_pre(state: GameState) -> bool:
    return "journal" in state.discovered_clues and state.get_fact("safe_code") is None


def _read_journal_effect(state: GameState) -> GameState:
    new_state = state.with_fact("safe_code", "1888")
    return GameState(
        location=new_state.location,
        inventory=new_state.inventory,
        discovered_clues=new_state.discovered_clues | {"safe_code"},
        solved_puzzles=new_state.solved_puzzles,
        unlocked_objects=new_state.unlocked_objects,
        known_facts=new_state.known_facts,
    )


def make_read_journal() -> Action:
    return Action(
        id="read_journal",
        name="Read the journal",
        description="Read the journal: reveals the safe code and that the safe is behind the painting.",
        preconditions=_read_journal_pre,
        effects=_read_journal_effect,
        cost=1,
        category="discovery",
    )


# ---------------------------------------------------------------------------
# Shared endgame
# ---------------------------------------------------------------------------

def _enter_safe_code_pre(state: GameState) -> bool:
    return (
        "safe" in state.unlocked_objects
        and state.get_fact("safe_code") is not None
        and "safe_unlocked" not in state.unlocked_objects
    )


def _enter_safe_code_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory,
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects | {"safe_unlocked"},
        known_facts=state.known_facts,
    )


def make_enter_safe_code() -> Action:
    return Action(
        id="enter_safe_code",
        name="Enter the safe code",
        description="Enter the known code into the safe's keypad.",
        preconditions=_enter_safe_code_pre,
        effects=_enter_safe_code_effect,
        cost=1,
        category="puzzle",
    )


def _inspect_safe_pre(state: GameState) -> bool:
    return "safe_unlocked" in state.unlocked_objects and "brass_key" not in state.inventory


def _inspect_safe_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory | {"brass_key"},
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects,
        known_facts=state.known_facts,
    )


def make_inspect_safe() -> Action:
    return Action(
        id="inspect_safe",
        name="Inspect the open safe",
        description="Look inside the unlocked safe and take the brass key.",
        preconditions=_inspect_safe_pre,
        effects=_inspect_safe_effect,
        cost=1,
        category="acquisition",
    )


def _use_brass_key_on_cabinet_pre(state: GameState) -> bool:
    return "brass_key" in state.inventory and "cabinet" not in state.unlocked_objects


def _use_brass_key_on_cabinet_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory - {"brass_key"},
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects | {"cabinet"},
        known_facts=state.known_facts,
    )


def make_use_brass_key_on_cabinet() -> Action:
    return Action(
        id="use_brass_key_on_cabinet",
        name="Use brass key on cabinet",
        description="Unlock the cabinet using the brass key.",
        preconditions=_use_brass_key_on_cabinet_pre,
        effects=_use_brass_key_on_cabinet_effect,
        cost=1,
        category="unlock",
    )


def _inspect_cabinet_pre(state: GameState) -> bool:
    return "cabinet" in state.unlocked_objects and "exit_key" not in state.inventory


def _inspect_cabinet_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory | {"exit_key"},
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects,
        known_facts=state.known_facts,
    )


def make_inspect_cabinet() -> Action:
    return Action(
        id="inspect_cabinet",
        name="Inspect the open cabinet",
        description="Look inside the unlocked cabinet and take the exit key.",
        preconditions=_inspect_cabinet_pre,
        effects=_inspect_cabinet_effect,
        cost=1,
        category="acquisition",
    )


def _use_exit_key_on_door_pre(state: GameState) -> bool:
    return "exit_key" in state.inventory and "exit" not in state.unlocked_objects


def _use_exit_key_on_door_effect(state: GameState) -> GameState:
    return GameState(
        location=state.location,
        inventory=state.inventory - {"exit_key"},
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects | {"exit"},
        known_facts=state.known_facts,
    )


def make_use_exit_key_on_door() -> Action:
    return Action(
        id="use_exit_key_on_door",
        name="Use exit key on door",
        description="Unlock the exit door using the exit key.",
        preconditions=_use_exit_key_on_door_pre,
        effects=_use_exit_key_on_door_effect,
        cost=1,
        category="unlock",
    )


def _move_to_exit_pre(state: GameState) -> bool:
    return "exit" in state.unlocked_objects and state.location != "exit"


def _move_to_exit_effect(state: GameState) -> GameState:
    return GameState(
        location="exit",
        inventory=state.inventory,
        discovered_clues=state.discovered_clues,
        solved_puzzles=state.solved_puzzles,
        unlocked_objects=state.unlocked_objects,
        known_facts=state.known_facts,
    )


def make_move_to_exit() -> Action:
    return Action(
        id="move_to_exit",
        name="Move to the exit",
        description="Walk to the now-unlocked exit door and leave the study.",
        preconditions=_move_to_exit_pre,
        effects=_move_to_exit_effect,
        cost=1,
        category="movement",
    )


# ---------------------------------------------------------------------------
# Registry builder and goal test
# ---------------------------------------------------------------------------

def build_registry() -> ActionRegistry:
    """Create an ActionRegistry containing every searchable puzzle
    action in the escape room, per PRD Appendix C.
    """
    registry = ActionRegistry()
    for make_action in (
        make_inspect_clock,
        make_solve_clock_puzzle,
        make_inspect_clock_compartment,
        make_inspect_painting,
        make_remove_painting,
        make_search_bookshelf,
        make_read_journal,
        make_enter_safe_code,
        make_inspect_safe,
        make_use_brass_key_on_cabinet,
        make_inspect_cabinet,
        make_use_exit_key_on_door,
        make_move_to_exit,
    ):
        registry.register(make_action())
    return registry


def is_goal(state: GameState) -> bool:
    """Goal test per PRD Appendix B."""
    return "exit" in state.unlocked_objects and state.location == "exit"