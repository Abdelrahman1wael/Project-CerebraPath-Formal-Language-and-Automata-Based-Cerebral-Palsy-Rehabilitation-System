from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TraceStep:
    step: int
    symbol: str
    from_state: str
    to_state: str
    note: str = ""


# ---------------------------------------------------------------------------
# 2.1 Finite Automaton: Rehabilitation Session State Machine (S0 - S6)
# ---------------------------------------------------------------------------

SESSION_FSM_STATES = {
    "S0": "Patient Registration",
    "S1": "Initial Assessment",
    "S2": "Therapy Exercise Selection",
    "S3": "Exercise in Progress",
    "S4": "Rest Period",
    "S5": "Session Completed",
    "S6": "Session Cancelled",
}

SESSION_FSM_TRANSITIONS: dict[tuple[str, str], str] = {
    ("S0", "Register"): "S1",
    ("S1", "Assessment completed"): "S2",
    ("S2", "Start exercise"): "S3",
    ("S3", "Rest required"): "S4",
    ("S4", "Resume"): "S3",
    ("S3", "Exercises completed"): "S5",
}

ACTIVE_FSM_STATES = {"S0", "S1", "S2", "S3", "S4"}


def simulate_session_fsm(inputs: list[str]) -> dict:
    """Simulate the S0-S6 rehabilitation session state machine."""
    state = "S0"
    trace: list[dict] = []
    for idx, event in enumerate(inputs, start=1):
        clean_event = event.strip()
        if clean_event == "Cancel" and state in ACTIVE_FSM_STATES:
            next_state = "S6"
        elif (state, clean_event) in SESSION_FSM_TRANSITIONS:
            next_state = SESSION_FSM_TRANSITIONS[(state, clean_event)]
        else:
            return {
                "accepted": False,
                "final_state": state,
                "final_state_label": SESSION_FSM_STATES[state],
                "trace": trace,
                "explanation": (
                    f"Rejected at step {idx}: input '{clean_event}' is not valid in state "
                    f"{state} ({SESSION_FSM_STATES[state]})."
                ),
                "mermaid": session_fsm_mermaid(trace, state),
            }
        trace.append(
            {
                "step": idx,
                "symbol": clean_event,
                "from_state": state,
                "to_state": next_state,
                "note": f"{SESSION_FSM_STATES[state]} -> {SESSION_FSM_STATES[next_state]}",
            }
        )
        state = next_state

    accepted = state == "S5"
    if state == "S5":
        explanation = "Accepted: Session completed all required workflow stages and reached S5 (Session Completed)."
    elif state == "S6":
        explanation = "Terminated in S6 (Session Cancelled). Workflow cancelled from an active state."
    else:
        explanation = (
            f"Incomplete workflow: ended in {state} ({SESSION_FSM_STATES[state]}) "
            "without reaching S5 (Session Completed)."
        )

    return {
        "accepted": accepted,
        "final_state": state,
        "final_state_label": SESSION_FSM_STATES[state],
        "trace": trace,
        "explanation": explanation,
        "mermaid": session_fsm_mermaid(trace, state),
    }


def session_fsm_mermaid(trace: list[dict] | None = None, current_state: str = "S0") -> str:
    lines = ["stateDiagram-v2", "    [*] --> S0"]
    for s, label in SESSION_FSM_STATES.items():
        lines.append(f'    {s}: {s} - {label}')
    for (src, sym), dst in SESSION_FSM_TRANSITIONS.items():
        lines.append(f"    {src} --> {dst}: {sym}")
    for s in sorted(ACTIVE_FSM_STATES):
        lines.append(f"    {s} --> S6: Cancel")
    lines.append("    S5 --> [*]")
    lines.append("    S6 --> [*]")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 2.2 Deterministic Finite Automaton (DFA)
# ---------------------------------------------------------------------------

@dataclass
class DFA:
    states: set[str]
    alphabet: set[str]
    transitions: dict[tuple[str, str], str]
    initial_state: str
    accepting_states: set[str]
    state_labels: dict[str, str] = field(default_factory=dict)

    def validate(self, sequence: str) -> dict:
        tokens = _tokenize_sequence(sequence)
        current = self.initial_state
        trace: list[dict] = []

        for idx, sym in enumerate(tokens, start=1):
            if sym not in self.alphabet:
                return {
                    "accepted": False,
                    "final_state": current,
                    "trace": trace,
                    "explanation": (
                        f"Rejected at step {idx}: symbol '{sym}' is not in alphabet "
                        f"Sigma = {{{', '.join(sorted(self.alphabet))}}}."
                    ),
                    "mermaid": self.to_mermaid(),
                }
            key = (current, sym)
            if key not in self.transitions:
                reason = self._rejection_hint(current, sym)
                return {
                    "accepted": False,
                    "final_state": current,
                    "trace": trace,
                    "explanation": f"Rejected at step {idx} on '{sym}' from state {current} ({self.state_labels.get(current, current)}). {reason}",
                    "mermaid": self.to_mermaid(),
                }
            nxt = self.transitions[key]
            trace.append(
                {
                    "step": idx,
                    "symbol": sym,
                    "from_state": current,
                    "to_state": nxt,
                    "note": f"{self.state_labels.get(current, current)} --({sym})--> {self.state_labels.get(nxt, nxt)}",
                }
            )
            current = nxt

        accepted = current in self.accepting_states
        if accepted:
            explanation = (
                f"Accepted: sequence '{' '.join(tokens)}' ended in accepting state "
                f"{current} ({self.state_labels.get(current, current)})."
            )
        else:
            explanation = (
                f"Rejected: sequence '{' '.join(tokens)}' ended in non-accepting state "
                f"{current} ({self.state_labels.get(current, current)}). Expected transition to an accepting state "
                f"({', '.join(sorted(self.accepting_states))})."
            )
        return {
            "accepted": accepted,
            "final_state": current,
            "trace": trace,
            "explanation": explanation,
            "mermaid": self.to_mermaid(),
        }

    def _rejection_hint(self, state: str, sym: str) -> str:
        if state == "q1" and sym == "E":
            return "Assessment (A) must happen before exercises (E)."
        if state == "q0" and sym != "R":
            return "Session must begin with Registration (R)."
        if state == "q5":
            return "Session is already completed; no further activities allowed."
        return "No valid transition exists for this symbol in the current state."

    def to_mermaid(self) -> str:
        lines = ["stateDiagram-v2", f"    [*] --> {self.initial_state}"]
        for s in sorted(self.states):
            label = self.state_labels.get(s, s)
            lines.append(f"    {s}: {s} ({label})")
        for (src, sym), dst in sorted(self.transitions.items()):
            lines.append(f"    {src} --> {dst}: {sym}")
        for f in sorted(self.accepting_states):
            lines.append(f"    {f} --> [*]")
        return "\n".join(lines)

    def formal_definition(self) -> dict:
        return {
            "Q": sorted(self.states),
            "Sigma": sorted(self.alphabet),
            "q0": self.initial_state,
            "F": sorted(self.accepting_states),
            "delta": [
                {"from": src, "symbol": sym, "to": dst}
                for (src, sym), dst in sorted(self.transitions.items())
            ],
        }


def build_rehab_dfa() -> DFA:
    """Section 2.2 DFA: Sigma = {R, A, E, P, C}."""
    return DFA(
        states={"q0", "q1", "q2", "q3", "q4", "q5"},
        alphabet={"R", "A", "E", "P", "C"},
        transitions={
            ("q0", "R"): "q1",
            ("q1", "A"): "q2",
            ("q2", "E"): "q3",
            ("q3", "E"): "q3",
            ("q3", "P"): "q4",
            ("q4", "E"): "q3",
            ("q3", "C"): "q5",
            ("q4", "C"): "q5",
        },
        initial_state="q0",
        accepting_states={"q5"},
        state_labels={
            "q0": "Unregistered",
            "q1": "Registered",
            "q2": "Assessed",
            "q3": "Exercising",
            "q4": "Paused",
            "q5": "Completed",
        },
    )


def build_lab_dfa() -> DFA:
    """Extended Lab DFA supporting Section 6 sequence R -> A -> E -> P -> E -> F."""
    return DFA(
        states={"q0", "q1", "q2", "q3", "q4", "q5"},
        alphabet={"R", "A", "B", "E", "C", "P", "F"},
        transitions={
            ("q0", "R"): "q1",
            ("q1", "A"): "q2",
            ("q1", "B"): "q2",
            ("q2", "E"): "q3",
            ("q2", "C"): "q3",
            ("q3", "E"): "q3",
            ("q3", "C"): "q3",
            ("q3", "P"): "q4",
            ("q4", "E"): "q3",
            ("q4", "C"): "q3",
            ("q2", "F"): "q5",
            ("q3", "F"): "q5",
            ("q4", "F"): "q5",
        },
        initial_state="q0",
        accepting_states={"q5"},
        state_labels={
            "q0": "Start",
            "q1": "Registered",
            "q2": "Assessed",
            "q3": "Active Therapy",
            "q4": "Paused",
            "q5": "Finished",
        },
    )


# ---------------------------------------------------------------------------
# 2.3 Nondeterministic Finite Automaton (NFA)
# ---------------------------------------------------------------------------

NFA_SYMBOL_ALIASES = {
    "ASSESSMENT": "A",
    "A": "A",
    "MOTOR": "M",
    "MOTOR ACTIVITY": "M",
    "M": "M",
    "COGNITIVE": "G",
    "COGNITIVE ACTIVITY": "G",
    "G": "G",
    "REST": "R",
    "R": "R",
    "COMPLETION": "C",
    "C": "C",
}


@dataclass
class NFA:
    states: set[str]
    alphabet: set[str]
    transitions: dict[tuple[str, str], set[str]]
    initial_state: str
    accepting_states: set[str]
    state_labels: dict[str, str] = field(default_factory=dict)

    def validate(self, sequence: str | list[str]) -> dict:
        if isinstance(sequence, str):
            raw_tokens = _tokenize_sequence(sequence)
        else:
            raw_tokens = [s.strip() for s in sequence if s.strip()]

        tokens = [NFA_SYMBOL_ALIASES.get(tok.upper(), tok.upper()) for tok in raw_tokens]
        active_paths: list[list[dict]] = [[{"state": self.initial_state, "symbol": None}]]
        current_states = {self.initial_state}
        step_snapshots: list[dict] = []

        for idx, sym in enumerate(tokens, start=1):
            next_states: set[str] = set()
            next_paths: list[list[dict]] = []
            for path in active_paths:
                cur = path[-1]["state"]
                targets = self.transitions.get((cur, sym), set())
                for tgt in sorted(targets):
                    next_states.add(tgt)
                    next_paths.append(path + [{"state": tgt, "symbol": sym}])

            step_snapshots.append(
                {
                    "step": idx,
                    "symbol": sym,
                    "from_states": sorted(current_states),
                    "to_states": sorted(next_states),
                }
            )
            current_states = next_states
            active_paths = next_paths

            if not current_states:
                return {
                    "accepted": False,
                    "active_states": [],
                    "valid_paths": [],
                    "steps": step_snapshots,
                    "explanation": f"Rejected at step {idx}: no NFA branch accepts '{sym}' from previous states.",
                    "mermaid": self.to_mermaid(),
                }

        accepting_paths = [
            p for p in active_paths if p[-1]["state"] in self.accepting_states
        ]
        accepted = len(accepting_paths) > 0
        if accepted:
            formatted = " -> ".join(step["state"] for step in accepting_paths[0])
            explanation = (
                f"Accepted: {len(accepting_paths)} valid NFA path(s) reached an accepting state "
                f"(e.g., {formatted})."
            )
        else:
            explanation = (
                f"Rejected: explored {len(active_paths)} path(s), ending in {sorted(current_states)}, "
                "none of which is an accepting state."
            )

        return {
            "accepted": accepted,
            "active_states": sorted(current_states),
            "valid_paths": [
                [f"{item['symbol'] or 'START'} -> {item['state']}" for item in p]
                for p in accepting_paths
            ],
            "steps": step_snapshots,
            "explanation": explanation,
            "mermaid": self.to_mermaid(),
        }

    def to_mermaid(self) -> str:
        lines = ["stateDiagram-v2", f"    [*] --> {self.initial_state}"]
        for s in sorted(self.states):
            lines.append(f"    {s}: {s} ({self.state_labels.get(s, s)})")
        for (src, sym), dsts in sorted(self.transitions.items()):
            for dst in sorted(dsts):
                lines.append(f"    {src} --> {dst}: {sym}")
        for f in sorted(self.accepting_states):
            lines.append(f"    {f} --> [*]")
        return "\n".join(lines)


def build_rehab_nfa() -> NFA:
    """
    Section 2.3 NFA representing 3 valid session paths:
      Path 1: Assessment (A) -> Motor (M) -> Rest (R) -> Completion (C)
      Path 2: Assessment (A) -> Cognitive (G) -> Completion (C)
      Path 3: Assessment (A) -> Motor (M) -> Cognitive (G) -> Completion (C)
    """
    return NFA(
        states={"n0", "n1", "n2_m1", "n2_m2", "n3_r", "n4_g", "n5_end"},
        alphabet={"A", "M", "G", "R", "C"},
        transitions={
            ("n0", "A"): {"n1"},
            # Nondeterministic choice after Assessment: Motor for Path 1 or Path 3, or Cognitive for Path 2
            ("n1", "M"): {"n2_m1", "n2_m2"},
            ("n1", "G"): {"n4_g"},
            # Path 1: Motor -> Rest -> Completion
            ("n2_m1", "R"): {"n3_r"},
            ("n3_r", "C"): {"n5_end"},
            # Path 3: Motor -> Cognitive -> Completion
            ("n2_m2", "G"): {"n4_g"},
            # Path 2 & 3 finish: Cognitive -> Completion
            ("n4_g", "C"): {"n5_end"},
        },
        initial_state="n0",
        accepting_states={"n5_end"},
        state_labels={
            "n0": "Start",
            "n1": "Assessed",
            "n2_m1": "Motor (Path 1)",
            "n2_m2": "Motor (Path 3)",
            "n3_r": "Rest",
            "n4_g": "Cognitive",
            "n5_end": "Completed",
        },
    )


# ---------------------------------------------------------------------------
# DFA Minimization (Partition Refinement / Hopcroft-style)
# ---------------------------------------------------------------------------

def minimize_dfa(dfa: DFA | None = None) -> dict:
    """Minimize a DFA using partition refinement and return equivalence classes."""
    if dfa is None:
        # Build a DFA with redundant states to demonstrate minimization clearly
        dfa = DFA(
            states={"q0", "q1", "q2", "q3a", "q3b", "q4a", "q4b", "q5"},
            alphabet={"R", "A", "E", "P", "C"},
            transitions={
                ("q0", "R"): "q1",
                ("q1", "A"): "q2",
                ("q2", "E"): "q3a",
                ("q3a", "E"): "q3b",
                ("q3b", "E"): "q3a",
                ("q3a", "P"): "q4a",
                ("q3b", "P"): "q4b",
                ("q4a", "E"): "q3a",
                ("q4b", "E"): "q3b",
                ("q3a", "C"): "q5",
                ("q3b", "C"): "q5",
                ("q4a", "C"): "q5",
                ("q4b", "C"): "q5",
            },
            initial_state="q0",
            accepting_states={"q5"},
            state_labels={
                "q0": "Unregistered",
                "q1": "Registered",
                "q2": "Assessed",
                "q3a": "Exercising (Set A)",
                "q3b": "Exercising (Set B)",
                "q4a": "Paused (After A)",
                "q4b": "Paused (After B)",
                "q5": "Completed",
            },
        )

    # Filter reachable states from initial_state
    reachable: set[str] = set()
    queue = [dfa.initial_state]
    while queue:
        cur = queue.pop(0)
        if cur in reachable:
            continue
        reachable.add(cur)
        for sym in dfa.alphabet:
            nxt = dfa.transitions.get((cur, sym))
            if nxt and nxt not in reachable:
                queue.append(nxt)

    non_accepting = reachable - dfa.accepting_states
    accepting = reachable & dfa.accepting_states
    partitions: list[set[str]] = [p for p in [accepting, non_accepting] if p]

    def find_group(state: str | None, parts: list[set[str]]) -> int:
        if state is None:
            return -1
        for i, p in enumerate(parts):
            if state in p:
                return i
        return -1

    changed = True
    while changed:
        changed = False
        new_partitions: list[set[str]] = []
        for group in partitions:
            buckets: dict[tuple[int, ...], set[str]] = {}
            for s in group:
                sig = tuple(
                    find_group(dfa.transitions.get((s, sym)), partitions)
                    for sym in sorted(dfa.alphabet)
                )
                buckets.setdefault(sig, set()).add(s)
            if len(buckets) > 1:
                changed = True
            new_partitions.extend(buckets.values())
        partitions = new_partitions

    # Build minimized DFA
    group_names = {}
    for idx, group in enumerate(sorted(partitions, key=lambda g: sorted(g)[0])):
        group_names[frozenset(group)] = f"M{idx}"

    def state_to_min(s: str) -> str:
        for grp, name in group_names.items():
            if s in grp:
                return name
        return s

    min_transitions: dict[tuple[str, str], str] = {}
    for grp, name in group_names.items():
        rep = sorted(grp)[0]
        for sym in sorted(dfa.alphabet):
            tgt = dfa.transitions.get((rep, sym))
            if tgt:
                min_transitions[(name, sym)] = state_to_min(tgt)

    min_initial = state_to_min(dfa.initial_state)
    min_accepting = sorted({state_to_min(s) for s in accepting})

    lines = ["stateDiagram-v2", f"    [*] --> {min_initial}"]
    for grp, name in sorted(group_names.items(), key=lambda x: x[1]):
        lines.append(f"    {name}: {name} {{{', '.join(sorted(grp))}}}")
    for (src, sym), dst in sorted(min_transitions.items()):
        lines.append(f"    {src} --> {dst}: {sym}")
    for f in min_accepting:
        lines.append(f"    {f} --> [*]")

    return {
        "original_state_count": len(reachable),
        "minimized_state_count": len(group_names),
        "equivalence_classes": [
            {"minimized_state": name, "original_states": sorted(grp)}
            for grp, name in sorted(group_names.items(), key=lambda x: x[1])
        ],
        "initial_state": min_initial,
        "accepting_states": min_accepting,
        "transitions": [
            {"from": src, "symbol": sym, "to": dst}
            for (src, sym), dst in sorted(min_transitions.items())
        ],
        "mermaid": "\n".join(lines),
    }


def _tokenize_sequence(sequence: str) -> list[str]:
    cleaned = sequence.replace("->", " ").replace(",", " ").strip()
    if " " in cleaned:
        return [tok.strip() for tok in cleaned.split() if tok.strip()]
    return list(cleaned)
