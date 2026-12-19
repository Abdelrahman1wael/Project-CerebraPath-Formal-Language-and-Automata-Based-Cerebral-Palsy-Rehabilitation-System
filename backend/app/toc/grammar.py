from __future__ import annotations

import random
import re
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# 2.4 Regular Expressions (Regex)
# ---------------------------------------------------------------------------

REGEX_PRESETS: dict[str, dict[str, str]] = {
    "session_activity": {
        "name": "Structured Rehabilitation Activity Log",
        "pattern": r"^R(A|B)((E|C)+P?)*F$",
        "description": "R=Registration, A=Motor / B=Cognitive assessment, E=Exercise / C=Cognitive activity, P=Pause, F=Finished",
        "example_valid": "RAEPEF",
        "example_invalid": "REEF",
    },
    "patient_id": {
        "name": "Patient Identification Format",
        "pattern": r"^CP-[0-9]{4}$",
        "description": "Prefix 'CP-' followed by 4 digits (e.g., CP-1001)",
        "example_valid": "CP-1001",
        "example_invalid": "PAT-12",
    },
    "session_code": {
        "name": "Session Code Format",
        "pattern": r"^SES-[0-9]{3}-[A-Z]{2}$",
        "description": "'SES-' + 3 digits + '-' + 2 uppercase letters (e.g., SES-101-MA)",
        "example_valid": "SES-101-MA",
        "example_invalid": "SES-10-1",
    },
    "exercise_record": {
        "name": "Exercise Activity Record",
        "pattern": r"^(MOTOR|COG|REST):[0-9]{1,3}m$",
        "description": "Activity category (MOTOR|COG|REST) followed by duration in minutes",
        "example_valid": "MOTOR:25m",
        "example_invalid": "MOTOR:abc",
    },
}


def validate_regex(sequence: str, pattern: str | None = None, preset_key: str = "session_activity") -> dict:
    preset = REGEX_PRESETS.get(preset_key, REGEX_PRESETS["session_activity"])
    used_pattern = pattern if pattern else preset["pattern"]
    normalized = sequence.replace("->", "").replace(" ", "").strip()

    try:
        compiled = re.compile(used_pattern)
    except re.error as exc:
        return {
            "accepted": False,
            "pattern": used_pattern,
            "normalized_input": normalized,
            "explanation": f"Invalid regular expression: {exc}",
        }

    match = compiled.fullmatch(normalized)
    if match:
        return {
            "accepted": True,
            "pattern": used_pattern,
            "normalized_input": normalized,
            "groups": list(match.groups()),
            "explanation": f"Accepted: '{normalized}' matches regex '{used_pattern}'.",
        }
    return {
        "accepted": False,
        "pattern": used_pattern,
        "normalized_input": normalized,
        "groups": [],
        "explanation": f"Rejected: '{normalized}' does not match regex '{used_pattern}'.",
    }


# ---------------------------------------------------------------------------
# 2.5 Context-Free Grammar (CFG) + Parse Trees + CYK + Ambiguity
# ---------------------------------------------------------------------------

CFG_PRODUCTIONS: dict[str, list[list[str]]] = {
    "S": [["Registration", "Assessment", "Program", "Completion"]],
    "Program": [["Activity"], ["Activity", "Program"]],
    "Activity": [["MotorExercise"], ["CognitiveExercise"], ["Rest"]],
    "MotorExercise": [["BalanceActivity"], ["MovementActivity"]],
    "CognitiveExercise": [["MemoryActivity"], ["AttentionActivity"]],
}

TERMINALS = {
    "Registration",
    "Assessment",
    "Rest",
    "Completion",
    "BalanceActivity",
    "MovementActivity",
    "MemoryActivity",
    "AttentionActivity",
}


def generate_cfg_program(num_activities: int = 3, seed: int | None = None) -> dict:
    """Generate a structurally valid rehabilitation program from the CFG G=(V, Sigma, P, S)."""
    rng = random.Random(seed)
    num_activities = max(1, min(num_activities, 8))

    activity_nodes: list[dict] = []
    tokens: list[str] = ["Registration", "Assessment"]

    for _ in range(num_activities):
        choice = rng.choice(["MotorExercise", "CognitiveExercise", "Rest"])
        if choice == "MotorExercise":
            leaf = rng.choice(["BalanceActivity", "MovementActivity"])
            activity_nodes.append({"label": "Activity", "children": [{"label": "MotorExercise", "children": [{"label": leaf}]}]})
            tokens.append(leaf)
        elif choice == "CognitiveExercise":
            leaf = rng.choice(["MemoryActivity", "AttentionActivity"])
            activity_nodes.append({"label": "Activity", "children": [{"label": "CognitiveExercise", "children": [{"label": leaf}]}]})
            tokens.append(leaf)
        else:
            activity_nodes.append({"label": "Activity", "children": [{"label": "Rest"}]})
            tokens.append("Rest")

    tokens.append("Completion")

    # Build right-recursive Program tree
    program_tree: dict | None = None
    for act_node in reversed(activity_nodes):
        if program_tree is None:
            program_tree = {"label": "Program", "children": [act_node]}
        else:
            program_tree = {"label": "Program", "children": [act_node, program_tree]}

    parse_tree = {
        "label": "S",
        "children": [
            {"label": "Registration"},
            {"label": "Assessment"},
            program_tree,
            {"label": "Completion"},
        ],
    }

    return {
        "tokens": tokens,
        "sequence": " ".join(tokens),
        "parse_tree": parse_tree,
        "mermaid": _tree_to_mermaid(parse_tree),
        "therapist_approval_required": True,
        "notice": "Educational model: generated plans must be approved by a qualified therapist before clinical use.",
    }


def parse_cfg_program(sequence: str) -> dict:
    """Validate and build a parse tree for a rehabilitation program string using recursive descent."""
    tokens = [tok.strip() for tok in sequence.replace("->", " ").split() if tok.strip()]
    if len(tokens) < 4:
        return {
            "accepted": False,
            "tokens": tokens,
            "parse_tree": None,
            "mermaid": "",
            "explanation": "Rejected: A valid CFG program requires at least Registration, Assessment, one Activity, and Completion.",
        }

    if tokens[0] != "Registration":
        return {
            "accepted": False,
            "tokens": tokens,
            "parse_tree": None,
            "mermaid": "",
            "explanation": f"Rejected at token 1: expected 'Registration', got '{tokens[0]}'.",
        }
    if tokens[1] != "Assessment":
        return {
            "accepted": False,
            "tokens": tokens,
            "parse_tree": None,
            "mermaid": "",
            "explanation": f"Rejected at token 2: expected 'Assessment', got '{tokens[1]}'.",
        }
    if tokens[-1] != "Completion":
        return {
            "accepted": False,
            "tokens": tokens,
            "parse_tree": None,
            "mermaid": "",
            "explanation": f"Rejected at final token: expected 'Completion', got '{tokens[-1]}'.",
        }

    middle = tokens[2:-1]
    activity_nodes: list[dict] = []
    for idx, tok in enumerate(middle, start=3):
        if tok in ("BalanceActivity", "MovementActivity"):
            activity_nodes.append({"label": "Activity", "children": [{"label": "MotorExercise", "children": [{"label": tok}]}]})
        elif tok in ("MemoryActivity", "AttentionActivity"):
            activity_nodes.append({"label": "Activity", "children": [{"label": "CognitiveExercise", "children": [{"label": tok}]}]})
        elif tok == "Rest":
            activity_nodes.append({"label": "Activity", "children": [{"label": "Rest"}]})
        else:
            return {
                "accepted": False,
                "tokens": tokens,
                "parse_tree": None,
                "mermaid": "",
                "explanation": f"Rejected at token {idx}: '{tok}' is not a valid Activity terminal.",
            }

    program_tree: dict | None = None
    for act_node in reversed(activity_nodes):
        if program_tree is None:
            program_tree = {"label": "Program", "children": [act_node]}
        else:
            program_tree = {"label": "Program", "children": [act_node, program_tree]}

    parse_tree = {
        "label": "S",
        "children": [
            {"label": "Registration"},
            {"label": "Assessment"},
            program_tree,
            {"label": "Completion"},
        ],
    }

    return {
        "accepted": True,
        "tokens": tokens,
        "parse_tree": parse_tree,
        "mermaid": _tree_to_mermaid(parse_tree),
        "explanation": f"Accepted: '{' '.join(tokens)}' is generated by CFG G=(V, Sigma, P, S).",
    }


def demonstrate_cfg_ambiguity(activities: list[str] | None = None) -> dict:
    """
    Demonstrate CFG ambiguity using:
      Ambiguous grammar: Program -> Program Program | Activity
    For 3 activities (e.g., BalanceActivity Rest MemoryActivity), there are 2 distinct parse trees:
      Tree 1 (Left-grouped):  (A1 A2) A3
      Tree 2 (Right-grouped): A1 (A2 A3)
    """
    acts = activities or ["BalanceActivity", "Rest", "MemoryActivity"]
    if len(acts) < 3:
        acts = ["BalanceActivity", "Rest", "MemoryActivity"]
    a1, a2, a3 = acts[0], acts[1], acts[2]

    tree_left = {
        "label": "Program",
        "children": [
            {
                "label": "Program",
                "children": [
                    {"label": "Program", "children": [{"label": a1}]},
                    {"label": "Program", "children": [{"label": a2}]},
                ],
            },
            {"label": "Program", "children": [{"label": a3}]},
        ],
    }
    tree_right = {
        "label": "Program",
        "children": [
            {"label": "Program", "children": [{"label": a1}]},
            {
                "label": "Program",
                "children": [
                    {"label": "Program", "children": [{"label": a2}]},
                    {"label": "Program", "children": [{"label": a3}]},
                ],
            },
        ],
    }
    return {
        "grammar": "Program -> Program Program | Activity",
        "sequence": f"{a1} {a2} {a3}",
        "is_ambiguous": True,
        "explanation": (
            "The grammar 'Program -> Program Program | Activity' is ambiguous because a sequence "
            "of 3 activities has 2 distinct parse trees (left-associative vs right-associative grouping). "
            "Rewriting it as 'Program -> Activity Program | Activity' removes the ambiguity."
        ),
        "trees": [
            {"name": "Left-Grouped Parse Tree", "tree": tree_left, "mermaid": _tree_to_mermaid(tree_left)},
            {"name": "Right-Grouped Parse Tree", "tree": tree_right, "mermaid": _tree_to_mermaid(tree_right)},
        ],
    }


def cyk_membership(tokens: list[str]) -> bool:
    """
    O(n^3) CYK membership test on a CNF-equivalent grammar for:
      Program -> Activity | Activity Program
      Activity -> a (any valid activity terminal)
    Used for complexity benchmarking and formal membership verification.
    """
    n = len(tokens)
    if n == 0:
        return False
    valid_terminals = {"BalanceActivity", "MovementActivity", "MemoryActivity", "AttentionActivity", "Rest", "A"}
    # table[i][j] holds set of nonterminals deriving tokens[i:i+j+1]
    table: list[list[set[str]]] = [[set() for _ in range(n)] for _ in range(n)]
    for i, tok in enumerate(tokens):
        if tok in valid_terminals:
            table[i][0].add("Activity")
            table[i][0].add("Program")

    for length in range(2, n + 1):
        for i in range(n - length + 1):
            for split in range(1, length):
                left = table[i][split - 1]
                right = table[i + split][length - split - 1]
                if "Activity" in left and "Program" in right:
                    table[i][length - 1].add("Program")
    return "Program" in table[0][n - 1]


def _tree_to_mermaid(tree: dict | None) -> str:
    if not tree:
        return ""
    lines = ["graph TD"]
    counter = [0]

    def walk(node: dict) -> str:
        node_id = f"N{counter[0]}"
        counter[0] += 1
        label = node["label"]
        lines.append(f'    {node_id}["{label}"]')
        for child in node.get("children", []):
            child_id = walk(child)
            lines.append(f"    {node_id} --> {child_id}")
        return node_id

    walk(tree)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 2.6 Pushdown Automaton (PDA)
# ---------------------------------------------------------------------------

def validate_pda(sequence: str, mode: str = "ab") -> dict:
    """
    Stack-based PDA validator:
      - mode='ab': validates L = { a^n b^n | n >= 0 } (e.g., aaabbb -> Accepted, aabbb -> Rejected)
      - mode='nested_tags': validates nested therapy groups like:
        Session ExerciseGroup Exercise1 Exercise2 RestGroup RestActivity EndRestGroup EndExerciseGroup EndSession
    """
    if mode == "nested_tags":
        return _validate_nested_tags_pda(sequence)

    cleaned = sequence.replace(" ", "").strip()
    stack: list[str] = ["$"]
    trace: list[dict] = []
    state = "q0"

    if cleaned == "":
        trace.append({"step": 0, "symbol": "ε", "state": "q_accept", "stack": ["$"], "action": "Empty string accepted (n=0)"})
        return {
            "accepted": True,
            "mode": mode,
            "final_stack": ["$"],
            "trace": trace,
            "explanation": "Accepted: empty string ε belongs to L = {a^n b^n | n >= 0} (n=0).",
        }

    for idx, ch in enumerate(cleaned, start=1):
        if ch == "a":
            if state != "q0":
                trace.append({"step": idx, "symbol": ch, "state": "q_reject", "stack": list(stack), "action": "Reject: 'a' cannot appear after 'b'"})
                return {
                    "accepted": False,
                    "mode": mode,
                    "final_stack": list(stack),
                    "trace": trace,
                    "explanation": f"Rejected at step {idx}: 'a' encountered after 'b' phase started.",
                }
            stack.append("A")
            trace.append({"step": idx, "symbol": ch, "state": state, "stack": list(stack), "action": "Push 'A' (open exercise group)"})
        elif ch == "b":
            state = "q1"
            if len(stack) <= 1 or stack[-1] != "A":
                trace.append({"step": idx, "symbol": ch, "state": "q_reject", "stack": list(stack), "action": "Reject: stack empty (unmatched 'b')"})
                return {
                    "accepted": False,
                    "mode": mode,
                    "final_stack": list(stack),
                    "trace": trace,
                    "explanation": f"Rejected at step {idx}: more closing 'b' symbols than opening 'a' symbols.",
                }
            stack.pop()
            trace.append({"step": idx, "symbol": ch, "state": state, "stack": list(stack), "action": "Pop 'A' (close exercise group)"})
        else:
            trace.append({"step": idx, "symbol": ch, "state": "q_reject", "stack": list(stack), "action": f"Reject: invalid symbol '{ch}'"})
            return {
                "accepted": False,
                "mode": mode,
                "final_stack": list(stack),
                "trace": trace,
                "explanation": f"Rejected at step {idx}: symbol '{ch}' is not in PDA alphabet {{a, b}}.",
            }

    accepted = len(stack) == 1 and stack[0] == "$"
    if accepted:
        explanation = f"Accepted: '{cleaned}' is balanced in L = {{a^n b^n | n >= 0}} and stack returned to ['$']."
    else:
        explanation = f"Rejected: unclosed opening groups remain on stack ({len(stack) - 1} 'A' symbol(s) unclosed)."

    return {
        "accepted": accepted,
        "mode": mode,
        "final_stack": list(stack),
        "trace": trace,
        "explanation": explanation,
    }


def _validate_nested_tags_pda(sequence: str) -> dict:
    tokens = [t.strip() for t in sequence.replace("->", " ").split() if t.strip()]
    open_to_close = {
        "Session": "SessionCompleted",
        "ExerciseGroup": "EndExerciseGroup",
        "RestGroup": "EndRestGroup",
    }
    close_to_open = {v: k for k, v in open_to_close.items()}
    stack: list[str] = ["$"]
    trace: list[dict] = []

    for idx, tok in enumerate(tokens, start=1):
        if tok in open_to_close:
            stack.append(tok)
            trace.append({"step": idx, "symbol": tok, "state": "q_open", "stack": list(stack), "action": f"Push '{tok}'"})
        elif tok in close_to_open:
            expected_open = close_to_open[tok]
            if len(stack) <= 1 or stack[-1] != expected_open:
                trace.append({"step": idx, "symbol": tok, "state": "q_reject", "stack": list(stack), "action": f"Mismatch: expected close for '{stack[-1]}'"})
                return {
                    "accepted": False,
                    "mode": "nested_tags",
                    "final_stack": list(stack),
                    "trace": trace,
                    "explanation": f"Rejected at step {idx}: '{tok}' does not match top of stack '{stack[-1]}'.",
                }
            stack.pop()
            trace.append({"step": idx, "symbol": tok, "state": "q_close", "stack": list(stack), "action": f"Pop '{expected_open}'"})
        else:
            trace.append({"step": idx, "symbol": tok, "state": "q_activity", "stack": list(stack), "action": f"Leaf activity '{tok}' (stack unchanged)"})

    accepted = len(stack) == 1 and stack[0] == "$" and len(tokens) > 0
    explanation = (
        "Accepted: all nested therapy groups opened and closed properly."
        if accepted
        else f"Rejected: unclosed nested group(s) on stack: {stack[1:]}."
    )
    return {
        "accepted": accepted,
        "mode": "nested_tags",
        "final_stack": list(stack),
        "trace": trace,
        "explanation": explanation,
    }
