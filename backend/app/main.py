from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, SessionLocal, engine, get_db
from app.models import (
    Activity,
    Automaton,
    Patient,
    SessionActivity,
    Therapist,
    TherapySession,
    ValidationResult,
)
from app.schemas import (
    BenchmarkRequest,
    CFGGenerateRequest,
    CFGParseRequest,
    FSMRequest,
    NFARequest,
    PDARequest,
    PatientCreate,
    RegexRequest,
    SequenceRequest,
    SessionCreate,
    TMRequest,
)
from app.seed import seed_database
from app.toc.analysis import (
    DECIDABILITY_PROBLEMS,
    check_dfa_emptiness,
    run_complexity_benchmark,
)
from app.toc.automata import (
    SESSION_FSM_STATES,
    build_lab_dfa,
    build_rehab_dfa,
    build_rehab_nfa,
    minimize_dfa,
    simulate_session_fsm,
)
from app.toc.grammar import (
    CFG_PRODUCTIONS,
    REGEX_PRESETS,
    demonstrate_cfg_ambiguity,
    generate_cfg_program,
    parse_cfg_program,
    validate_pda,
    validate_regex,
)
from app.toc.turing_machine import simulate_turing_machine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="CerebraPath API",
    description="Educational Theory of Computation Laboratory for Cerebral Palsy Rehabilitation Workflows",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "system": "CerebraPath Theory of Computation Laboratory",
        "disclaimer": "Educational computational model only; not a medical diagnostic or treatment-decision system.",
    }


# ---------------------------------------------------------------------------
# Automata Engine Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/automata/definitions")
def get_automata_definitions():
    dfa = build_rehab_dfa()
    lab_dfa = build_lab_dfa()
    nfa = build_rehab_nfa()
    return {
        "fsm_states": SESSION_FSM_STATES,
        "dfa": {**dfa.formal_definition(), "mermaid": dfa.to_mermaid()},
        "lab_dfa": {**lab_dfa.formal_definition(), "mermaid": lab_dfa.to_mermaid()},
        "nfa": {
            "Q": sorted(nfa.states),
            "Sigma": sorted(nfa.alphabet),
            "q0": nfa.initial_state,
            "F": sorted(nfa.accepting_states),
            "mermaid": nfa.to_mermaid(),
        },
    }


@app.post("/api/automata/fsm")
def run_session_fsm(req: FSMRequest):
    return simulate_session_fsm(req.inputs)


@app.post("/api/automata/dfa")
def run_dfa(req: SequenceRequest, db: Session = Depends(get_db)):
    dfa = build_lab_dfa() if req.mode == "lab" else build_rehab_dfa()
    result = dfa.validate(req.sequence)
    _log_validation(db, req.session_id, "DFA", req.sequence, result["accepted"], result["explanation"])
    return result


@app.post("/api/automata/nfa")
def run_nfa(req: NFARequest, db: Session = Depends(get_db)):
    nfa = build_rehab_nfa()
    result = nfa.validate(req.sequence)
    seq_str = req.sequence if isinstance(req.sequence, str) else " -> ".join(req.sequence)
    _log_validation(db, req.session_id, "NFA", seq_str, result["accepted"], result["explanation"])
    return result


@app.get("/api/automata/minimize")
def run_dfa_minimization():
    return minimize_dfa()


# ---------------------------------------------------------------------------
# Grammar Engine Endpoints (Regex, CFG, PDA)
# ---------------------------------------------------------------------------

@app.get("/api/grammar/presets")
def get_grammar_presets():
    return {"regex_presets": REGEX_PRESETS, "cfg_productions": CFG_PRODUCTIONS}


@app.post("/api/grammar/regex")
def run_regex(req: RegexRequest, db: Session = Depends(get_db)):
    result = validate_regex(req.sequence, pattern=req.pattern, preset_key=req.preset_key)
    _log_validation(db, req.session_id, "REGEX", req.sequence, result["accepted"], result["explanation"])
    return result


@app.post("/api/grammar/cfg/generate")
def run_cfg_generate(req: CFGGenerateRequest):
    return generate_cfg_program(num_activities=req.num_activities, seed=req.seed)


@app.post("/api/grammar/cfg/parse")
def run_cfg_parse(req: CFGParseRequest):
    return parse_cfg_program(req.sequence)


@app.get("/api/grammar/cfg/ambiguity")
def run_cfg_ambiguity():
    return demonstrate_cfg_ambiguity()


@app.post("/api/grammar/pda")
def run_pda(req: PDARequest, db: Session = Depends(get_db)):
    result = validate_pda(req.sequence, mode=req.mode)
    _log_validation(db, req.session_id, "PDA", req.sequence, result["accepted"], result["explanation"])
    return result


# ---------------------------------------------------------------------------
# Turing Machine Simulator Endpoints
# ---------------------------------------------------------------------------

@app.post("/api/tm/simulate")
def run_tm(req: TMRequest):
    custom = [t.model_dump() for t in req.custom_transitions] if req.custom_transitions else None
    accept_set = set(req.accept_states) if req.accept_states else None
    return simulate_turing_machine(
        input_sequence=req.sequence,
        custom_transitions=custom,
        initial_state=req.initial_state,
        accept_states=accept_set,
        max_steps=req.max_steps,
    )


# ---------------------------------------------------------------------------
# Unified Lab Endpoint (Section 6 Demonstration)
# ---------------------------------------------------------------------------

@app.post("/api/lab/evaluate")
def evaluate_unified_lab(req: SequenceRequest):
    lab_dfa = build_lab_dfa()
    dfa_res = lab_dfa.validate(req.sequence)
    regex_res = validate_regex(req.sequence, preset_key="session_activity")
    tm_res = simulate_turing_machine(req.sequence)
    return {
        "input": req.sequence,
        "dfa": dfa_res,
        "regex": regex_res,
        "turing_machine": tm_res,
        "workflow_status": "Completed" if (dfa_res["accepted"] and regex_res["accepted"] and tm_res["accepted"]) else "Incomplete / Rejected",
    }


# ---------------------------------------------------------------------------
# Decidability & Complexity Analyzer Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/analysis/decidability")
def get_decidability(include_accepting: bool = True):
    return {
        "problems": DECIDABILITY_PROBLEMS,
        "live_emptiness_check": check_dfa_emptiness(include_accepting=include_accepting),
    }


@app.post("/api/analysis/complexity")
def run_complexity(req: BenchmarkRequest):
    return run_complexity_benchmark(req.sizes)


# ---------------------------------------------------------------------------
# Patient Management & Persistence Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/patients")
def list_patients(db: Session = Depends(get_db)):
    patients = db.query(Patient).order_by(Patient.patient_id).all()
    return [
        {
            "patient_id": p.patient_id,
            "patient_code": p.patient_code,
            "name": p.name,
            "date_of_birth": p.date_of_birth.isoformat(),
            "notes": p.notes,
        }
        for p in patients
    ]


@app.post("/api/patients", status_code=201)
def create_patient(payload: PatientCreate, db: Session = Depends(get_db)):
    existing = db.query(Patient).filter(Patient.patient_code == payload.patient_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Patient code already exists.")
    patient = Patient(**payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return {
        "patient_id": patient.patient_id,
        "patient_code": patient.patient_code,
        "name": patient.name,
        "date_of_birth": patient.date_of_birth.isoformat(),
        "notes": patient.notes,
    }


@app.get("/api/therapists")
def list_therapists(db: Session = Depends(get_db)):
    return [
        {"therapist_id": t.therapist_id, "name": t.name, "specialization": t.specialization}
        for t in db.query(Therapist).all()
    ]


@app.get("/api/activities")
def list_activities(db: Session = Depends(get_db)):
    return [
        {
            "activity_id": a.activity_id,
            "activity_name": a.activity_name,
            "symbol": a.symbol,
            "category": a.category,
        }
        for a in db.query(Activity).all()
    ]


@app.get("/api/sessions")
def list_sessions(db: Session = Depends(get_db)):
    sessions = db.query(TherapySession).order_by(TherapySession.session_id.desc()).all()
    output = []
    for s in sessions:
        seq = [sa.activity.symbol for sa in s.session_activities]
        output.append(
            {
                "session_id": s.session_id,
                "session_code": s.session_code,
                "patient_id": s.patient_id,
                "patient_name": s.patient.name,
                "therapist_id": s.therapist_id,
                "therapist_name": s.therapist.name,
                "date": s.date.isoformat(),
                "therapist_approved": s.therapist_approved,
                "activity_sequence": " -> ".join(seq),
            }
        )
    return output


@app.post("/api/sessions", status_code=201)
def create_session(payload: SessionCreate, db: Session = Depends(get_db)):
    if db.query(TherapySession).filter(TherapySession.session_code == payload.session_code).first():
        raise HTTPException(status_code=400, detail="Session code already exists.")
    session = TherapySession(
        session_code=payload.session_code,
        patient_id=payload.patient_id,
        therapist_id=payload.therapist_id,
        date=payload.date,
        therapist_approved=payload.therapist_approved,
    )
    db.add(session)
    db.flush()
    activities = {a.symbol: a.activity_id for a in db.query(Activity).all()}
    for idx, sym in enumerate(payload.activity_symbols, start=1):
        act_id = activities.get(sym.upper())
        if act_id:
            db.add(SessionActivity(session_id=session.session_id, activity_id=act_id, sequence_number=idx))
    db.commit()
    return {"session_id": session.session_id, "session_code": session.session_code}


@app.get("/api/validations")
def list_validations(limit: int = 20, db: Session = Depends(get_db)):
    rows = db.query(ValidationResult).order_by(ValidationResult.result_id.desc()).limit(limit).all()
    return [
        {
            "result_id": r.result_id,
            "session_id": r.session_id,
            "engine_type": r.engine_type,
            "input_sequence": r.input_sequence,
            "accepted": r.accepted,
            "explanation": r.explanation,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@app.get("/api/automata/stored")
def list_stored_automata(db: Session = Depends(get_db)):
    rows = db.query(Automaton).all()
    return [
        {
            "automaton_id": a.automaton_id,
            "name": a.name,
            "automaton_type": a.automaton_type,
            "initial_state": a.initial_state,
            "description": a.description,
            "state_count": len(a.states),
            "transition_count": len(a.transitions),
        }
        for a in rows
    ]


def _log_validation(
    db: Session,
    session_id: int | None,
    engine_type: str,
    input_sequence: str,
    accepted: bool,
    explanation: str,
) -> None:
    record = ValidationResult(
        session_id=session_id,
        engine_type=engine_type,
        input_sequence=input_sequence[:255],
        accepted=accepted,
        explanation=explanation,
    )
    db.add(record)
    db.commit()
