import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.toc.analysis import check_dfa_emptiness, run_complexity_benchmark
from app.toc.automata import (
    build_lab_dfa,
    build_rehab_dfa,
    build_rehab_nfa,
    minimize_dfa,
    simulate_session_fsm,
)
from app.toc.grammar import (
    cyk_membership,
    demonstrate_cfg_ambiguity,
    generate_cfg_program,
    parse_cfg_program,
    validate_pda,
    validate_regex,
)
from app.toc.turing_machine import simulate_turing_machine


def test_session_fsm():
    ok = simulate_session_fsm(
        ["Register", "Assessment completed", "Start exercise", "Rest required", "Resume", "Exercises completed"]
    )
    assert ok["accepted"] is True
    assert ok["final_state"] == "S5"

    cancelled = simulate_session_fsm(["Register", "Cancel"])
    assert cancelled["accepted"] is False
    assert cancelled["final_state"] == "S6"

    invalid = simulate_session_fsm(["Start exercise"])
    assert invalid["accepted"] is False


def test_dfa_validation():
    dfa = build_rehab_dfa()
    assert dfa.validate("RAEEPEC")["accepted"] is True
    rejected = dfa.validate("REEAC")
    assert rejected["accepted"] is False
    assert "Assessment (A) must happen before exercises (E)" in rejected["explanation"]

    lab_dfa = build_lab_dfa()
    assert lab_dfa.validate("R -> A -> E -> P -> E -> F")["accepted"] is True


def test_nfa_validation():
    nfa = build_rehab_nfa()
    assert nfa.validate(["Assessment", "Motor Activity", "Rest", "Completion"])["accepted"] is True
    assert nfa.validate(["Assessment", "Cognitive Activity", "Completion"])["accepted"] is True
    assert nfa.validate(["Assessment", "Motor Activity", "Cognitive Activity", "Completion"])["accepted"] is True
    assert nfa.validate(["Motor Activity", "Completion"])["accepted"] is False


def test_dfa_minimization():
    res = minimize_dfa()
    assert res["original_state_count"] == 8
    assert res["minimized_state_count"] == 6


def test_regex_validation():
    assert validate_regex("RAEEPF", preset_key="session_activity")["accepted"] is True
    assert validate_regex("R -> A -> E -> P -> E -> F", preset_key="session_activity")["accepted"] is True
    assert validate_regex("REEF", preset_key="session_activity")["accepted"] is False
    assert validate_regex("CP-1001", preset_key="patient_id")["accepted"] is True
    assert validate_regex("SES-101-MA", preset_key="session_code")["accepted"] is True


def test_cfg_and_ambiguity():
    gen = generate_cfg_program(num_activities=3, seed=42)
    parsed = parse_cfg_program(gen["sequence"])
    assert parsed["accepted"] is True

    example = parse_cfg_program("Registration Assessment BalanceActivity Rest MemoryActivity Completion")
    assert example["accepted"] is True

    amb = demonstrate_cfg_ambiguity()
    assert amb["is_ambiguous"] is True
    assert len(amb["trees"]) == 2
    assert cyk_membership(["BalanceActivity", "Rest", "MemoryActivity"]) is True


def test_pda_validation():
    assert validate_pda("aaabbb", mode="ab")["accepted"] is True
    assert validate_pda("aabb", mode="ab")["accepted"] is True
    assert validate_pda("aabbb", mode="ab")["accepted"] is False
    assert validate_pda("Session ExerciseGroup Exercise1 RestGroup RestActivity EndRestGroup EndExerciseGroup SessionCompleted", mode="nested_tags")["accepted"] is True
    assert validate_pda("Session ExerciseGroup EndRestGroup SessionCompleted", mode="nested_tags")["accepted"] is False


def test_turing_machine_and_utm():
    tm = simulate_turing_machine("R A E P E F")
    assert tm["accepted"] is True
    assert tm["final_state"] == "q_accept"

    bad_tm = simulate_turing_machine("R E F")
    assert bad_tm["accepted"] is False

    # UTM custom machine: flips 'a' -> 'b' and accepts on '_'
    utm = simulate_turing_machine(
        "aa",
        custom_transitions=[
            {"state": "q0", "read": "a", "next_state": "q0", "write": "b", "move": "R"},
            {"state": "q0", "read": "_", "next_state": "q_accept", "write": "_", "move": "S"},
        ],
    )
    assert utm["accepted"] is True
    assert "".join(utm["final_tape"]).startswith("bb")


def test_decidability_and_complexity():
    non_empty = check_dfa_emptiness(include_accepting=True)
    assert non_empty["is_empty"] is False
    empty = check_dfa_emptiness(include_accepting=False)
    assert empty["is_empty"] is True

    bench = run_complexity_benchmark([4, 8])
    assert len(bench["benchmarks"]) == 2


def test_fastapi_endpoints():
    with TestClient(app) as client:
        assert client.get("/api/health").status_code == 200
        lab = client.post("/api/lab/evaluate", json={"sequence": "R -> A -> E -> P -> E -> F"})
        assert lab.status_code == 200
        assert lab.json()["workflow_status"] == "Completed"

        patients = client.get("/api/patients")
        assert patients.status_code == 200
        assert len(patients.json()) >= 3
