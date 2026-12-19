from __future__ import annotations

from dataclasses import dataclass


@dataclass
class TMTransition:
    next_state: str
    write_symbol: str
    direction: str  # "L", "R", or "S"
    description: str = ""


# Default Rehabilitation Workflow Turing Machine (Section 2.7)
# Processes input like: R A E P E F
DEFAULT_TM_TRANSITIONS: dict[tuple[str, str], TMTransition] = {
    ("q0", "R"): TMTransition("q1", "r", "R", "Read registration (R), mark 'r', move Right"),
    ("q1", "A"): TMTransition("q2", "a", "R", "Verify motor assessment (A), mark 'a', move Right"),
    ("q1", "B"): TMTransition("q2", "b", "R", "Verify cognitive assessment (B), mark 'b', move Right"),
    ("q2", "E"): TMTransition("q3", "e", "R", "Process exercise (E), mark 'e', move Right"),
    ("q2", "C"): TMTransition("q3", "c", "R", "Process cognitive activity (C), mark 'c', move Right"),
    ("q3", "E"): TMTransition("q3", "e", "R", "Process exercise (E), mark 'e', move Right"),
    ("q3", "C"): TMTransition("q3", "c", "R", "Process cognitive activity (C), mark 'c', move Right"),
    ("q3", "P"): TMTransition("q4", "p", "R", "Process rest/pause (P), mark 'p', move Right"),
    ("q4", "E"): TMTransition("q3", "e", "R", "Resume exercise (E) after rest, mark 'e', move Right"),
    ("q4", "C"): TMTransition("q3", "c", "R", "Resume cognitive activity (C) after rest, mark 'c', move Right"),
    ("q3", "F"): TMTransition("q5", "f", "R", "Verify completion (F), mark 'f', move Right"),
    ("q4", "F"): TMTransition("q5", "f", "R", "Verify completion (F) after rest, mark 'f', move Right"),
    ("q5", "_"): TMTransition("q_accept", "_", "S", "End of tape reached cleanly -> ACCEPT"),
}


def simulate_turing_machine(
    input_sequence: str,
    custom_transitions: list[dict] | None = None,
    initial_state: str = "q0",
    accept_states: set[str] | None = None,
    max_steps: int = 200,
) -> dict:
    """
    Simulate a deterministic single-tape Turing Machine.
    When custom_transitions is provided, acts as a Universal Turing Machine (UTM)
    interpreting an arbitrary encoded machine definition.
    """
    tokens = _parse_tape_tokens(input_sequence)
    tape = list(tokens) if tokens else ["_"]
    head = 0
    state = initial_state
    accept_set = accept_states or {"q_accept"}

    if custom_transitions is not None:
        table: dict[tuple[str, str], TMTransition] = {}
        for row in custom_transitions:
            table[(row["state"], row["read"])] = TMTransition(
                next_state=row["next_state"],
                write_symbol=row["write"],
                direction=row.get("move", "R").upper(),
                description=row.get("description", f"δ({row['state']}, {row['read']}) -> ({row['next_state']}, {row['write']}, {row.get('move', 'R')})"),
            )
    else:
        table = DEFAULT_TM_TRANSITIONS

    trace: list[dict] = []
    step = 0

    while step < max_steps:
        if head < 0:
            tape.insert(0, "_")
            head = 0
        elif head >= len(tape):
            tape.append("_")

        current_symbol = tape[head]
        if state in accept_set:
            return {
                "accepted": True,
                "halted": True,
                "final_state": state,
                "final_tape": tape,
                "head": head,
                "steps_taken": step,
                "trace": trace,
                "transition_table": _serialize_table(table),
                "explanation": f"Accepted in {step} steps: Turing Machine halted in accepting state {state}.",
            }

        key = (state, current_symbol)
        if key not in table:
            return {
                "accepted": False,
                "halted": True,
                "final_state": "q_reject",
                "final_tape": tape,
                "head": head,
                "steps_taken": step,
                "trace": trace,
                "transition_table": _serialize_table(table),
                "explanation": (
                    f"Rejected at step {step}: no transition δ({state}, '{current_symbol}') defined. "
                    "Workflow rule violated."
                ),
            }

        trans = table[key]
        step += 1
        snapshot_tape = list(tape)
        tape[head] = trans.write_symbol
        next_head = head + (1 if trans.direction == "R" else -1 if trans.direction == "L" else 0)

        trace.append(
            {
                "step": step,
                "state": state,
                "read": current_symbol,
                "write": trans.write_symbol,
                "move": trans.direction,
                "next_state": trans.next_state,
                "head": head,
                "tape_before": snapshot_tape,
                "tape_after": list(tape),
                "description": trans.description,
            }
        )
        state = trans.next_state
        head = next_head

    return {
        "accepted": False,
        "halted": False,
        "final_state": state,
        "final_tape": tape,
        "head": head,
        "steps_taken": step,
        "trace": trace,
        "transition_table": _serialize_table(table),
        "explanation": f"Stopped after {max_steps} steps without halting (step limit reached).",
    }


def _parse_tape_tokens(seq: str) -> list[str]:
    cleaned = seq.replace("->", " ").replace(",", " ").strip()
    if not cleaned:
        return []
    if " " in cleaned:
        return [t.strip() for t in cleaned.split() if t.strip()]
    return list(cleaned)


def _serialize_table(table: dict[tuple[str, str], TMTransition]) -> list[dict]:
    return [
        {
            "state": state,
            "read": read,
            "next_state": tr.next_state,
            "write": tr.write_symbol,
            "move": tr.direction,
            "description": tr.description,
        }
        for (state, read), tr in sorted(table.items())
    ]
