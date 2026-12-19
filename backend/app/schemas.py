from datetime import date
from pydantic import BaseModel, Field


class FSMRequest(BaseModel):
    inputs: list[str]


class SequenceRequest(BaseModel):
    sequence: str
    mode: str = "standard"  # "standard" (RAEEPEC) or "lab" (R A E P E F)
    session_id: int | None = None


class NFARequest(BaseModel):
    sequence: str | list[str]
    session_id: int | None = None


class RegexRequest(BaseModel):
    sequence: str
    pattern: str | None = None
    preset_key: str = "session_activity"
    session_id: int | None = None


class CFGGenerateRequest(BaseModel):
    num_activities: int = Field(default=3, ge=1, le=8)
    seed: int | None = None


class CFGParseRequest(BaseModel):
    sequence: str


class PDARequest(BaseModel):
    sequence: str
    mode: str = "ab"  # "ab" or "nested_tags"
    session_id: int | None = None


class TMTransitionIn(BaseModel):
    state: str
    read: str
    next_state: str
    write: str
    move: str = "R"
    description: str = ""


class TMRequest(BaseModel):
    sequence: str
    custom_transitions: list[TMTransitionIn] | None = None
    initial_state: str = "q0"
    accept_states: list[str] | None = None
    max_steps: int = Field(default=200, ge=1, le=1000)


class BenchmarkRequest(BaseModel):
    sizes: list[int] | None = None


class PatientCreate(BaseModel):
    patient_code: str
    name: str
    date_of_birth: date
    notes: str | None = None


class SessionCreate(BaseModel):
    session_code: str
    patient_id: int
    therapist_id: int
    date: date
    therapist_approved: bool = False
    activity_symbols: list[str] = Field(default_factory=lambda: ["R", "A", "E", "P", "E", "F"])
