from datetime import date
from sqlalchemy.orm import Session

from app.models import (
    Activity,
    Automaton,
    AutomatonState,
    Patient,
    SessionActivity,
    Therapist,
    TherapySession,
    Transition,
    ValidationResult,
)


def seed_database(db: Session) -> None:
    """Populate initial educational data if the database is empty."""
    if db.query(Patient).first() is not None:
        return

    patients = [
        Patient(
            patient_code="CP-1001",
            name="Maya Lin",
            date_of_birth=date(2016, 4, 12),
            notes="Educational profile: spastic diplegia motor & balance workflow model.",
        ),
        Patient(
            patient_code="CP-1002",
            name="Noah Patel",
            date_of_birth=date(2014, 9, 23),
            notes="Educational profile: combined motor and cognitive attention workflow model.",
        ),
        Patient(
            patient_code="CP-1003",
            name="Sofia Alvarez",
            date_of_birth=date(2018, 1, 8),
            notes="Educational profile: fine-motor & rest-interval workflow model.",
        ),
    ]
    db.add_all(patients)

    therapists = [
        Therapist(name="Dr. Elena Vance", specialization="Pediatric Neurorehabilitation"),
        Therapist(name="Marcus Thorne, PT", specialization="Motor & Balance Therapy"),
    ]
    db.add_all(therapists)

    activities = [
        Activity(activity_name="Patient Registration", symbol="R", category="Administrative"),
        Activity(activity_name="Motor Assessment", symbol="A", category="Assessment"),
        Activity(activity_name="Cognitive Assessment", symbol="B", category="Assessment"),
        Activity(activity_name="Balance & Movement Exercise", symbol="E", category="Motor"),
        Activity(activity_name="Cognitive Memory/Attention Activity", symbol="C", category="Cognitive"),
        Activity(activity_name="Rest / Pause Period", symbol="P", category="Recovery"),
        Activity(activity_name="Session Completion", symbol="F", category="Completion"),
    ]
    db.add_all(activities)
    db.flush()

    sessions = [
        TherapySession(
            session_code="SES-101-MA",
            patient_id=patients[0].patient_id,
            therapist_id=therapists[0].therapist_id,
            date=date(2026, 12, 10),
            therapist_approved=True,
        ),
        TherapySession(
            session_code="SES-102-MC",
            patient_id=patients[1].patient_id,
            therapist_id=therapists[1].therapist_id,
            date=date(2026, 12, 14),
            therapist_approved=True,
        ),
    ]
    db.add_all(sessions)
    db.flush()

    symbol_map = {a.symbol: a.activity_id for a in activities}
    for idx, sym in enumerate(["R", "A", "E", "P", "E", "F"], start=1):
        db.add(SessionActivity(session_id=sessions[0].session_id, activity_id=symbol_map[sym], sequence_number=idx))
    for idx, sym in enumerate(["R", "B", "C", "E", "F"], start=1):
        db.add(SessionActivity(session_id=sessions[1].session_id, activity_id=symbol_map[sym], sequence_number=idx))

    # Seed DFA definition in DB
    dfa = Automaton(
        name="RehabSessionDFA",
        automaton_type="DFA",
        initial_state="q0",
        description="Formal DFA M=(Q, Sigma, delta, q0, F) validating R -> A -> (E|P)+ -> C",
    )
    db.add(dfa)
    db.flush()

    dfa_states = [
        AutomatonState(automaton_id=dfa.automaton_id, state_name="q0", is_accepting=False, label="Unregistered"),
        AutomatonState(automaton_id=dfa.automaton_id, state_name="q1", is_accepting=False, label="Registered"),
        AutomatonState(automaton_id=dfa.automaton_id, state_name="q2", is_accepting=False, label="Assessed"),
        AutomatonState(automaton_id=dfa.automaton_id, state_name="q3", is_accepting=False, label="Exercising"),
        AutomatonState(automaton_id=dfa.automaton_id, state_name="q4", is_accepting=False, label="Paused"),
        AutomatonState(automaton_id=dfa.automaton_id, state_name="q5", is_accepting=True, label="Completed"),
    ]
    db.add_all(dfa_states)

    dfa_transitions = [
        Transition(automaton_id=dfa.automaton_id, from_state="q0", input_symbol="R", to_state="q1"),
        Transition(automaton_id=dfa.automaton_id, from_state="q1", input_symbol="A", to_state="q2"),
        Transition(automaton_id=dfa.automaton_id, from_state="q2", input_symbol="E", to_state="q3"),
        Transition(automaton_id=dfa.automaton_id, from_state="q3", input_symbol="E", to_state="q3"),
        Transition(automaton_id=dfa.automaton_id, from_state="q3", input_symbol="P", to_state="q4"),
        Transition(automaton_id=dfa.automaton_id, from_state="q4", input_symbol="E", to_state="q3"),
        Transition(automaton_id=dfa.automaton_id, from_state="q3", input_symbol="C", to_state="q5"),
        Transition(automaton_id=dfa.automaton_id, from_state="q4", input_symbol="C", to_state="q5"),
    ]
    db.add_all(dfa_transitions)

    db.add(
        ValidationResult(
            session_id=sessions[0].session_id,
            engine_type="DFA",
            input_sequence="RAEEPEC",
            accepted=True,
            explanation="Initial seeded validation: RAEEPEC reached accepting state q5 (Completed).",
        )
    )
    db.commit()
