from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Patient(Base):
    __tablename__ = "patients"

    patient_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    sessions: Mapped[list["TherapySession"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )


class Therapist(Base):
    __tablename__ = "therapists"

    therapist_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    specialization: Mapped[str] = mapped_column(String(120), nullable=False)

    sessions: Mapped[list["TherapySession"]] = relationship(
        back_populates="therapist", cascade="all, delete-orphan"
    )


class TherapySession(Base):
    __tablename__ = "therapy_sessions"

    session_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.patient_id", ondelete="CASCADE"))
    therapist_id: Mapped[int] = mapped_column(ForeignKey("therapists.therapist_id", ondelete="CASCADE"))
    date: Mapped[date] = mapped_column(Date, nullable=False)
    therapist_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    patient: Mapped["Patient"] = relationship(back_populates="sessions")
    therapist: Mapped["Therapist"] = relationship(back_populates="sessions")
    session_activities: Mapped[list["SessionActivity"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="SessionActivity.sequence_number",
    )
    validation_results: Mapped[list["ValidationResult"]] = relationship(back_populates="session")


class Activity(Base):
    __tablename__ = "activities"

    activity_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    activity_name: Mapped[str] = mapped_column(String(120), nullable=False)
    symbol: Mapped[str] = mapped_column(String(8), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)

    session_links: Mapped[list["SessionActivity"]] = relationship(back_populates="activity")


class SessionActivity(Base):
    __tablename__ = "session_activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("therapy_sessions.session_id", ondelete="CASCADE"))
    activity_id: Mapped[int] = mapped_column(ForeignKey("activities.activity_id", ondelete="CASCADE"))
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)

    session: Mapped["TherapySession"] = relationship(back_populates="session_activities")
    activity: Mapped["Activity"] = relationship(back_populates="session_links")


class Automaton(Base):
    __tablename__ = "automata"

    automaton_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    automaton_type: Mapped[str] = mapped_column(String(32), nullable=False)
    initial_state: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    states: Mapped[list["AutomatonState"]] = relationship(
        back_populates="automaton", cascade="all, delete-orphan"
    )
    transitions: Mapped[list["Transition"]] = relationship(
        back_populates="automaton", cascade="all, delete-orphan"
    )


class AutomatonState(Base):
    __tablename__ = "automata_states"

    state_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    automaton_id: Mapped[int] = mapped_column(ForeignKey("automata.automaton_id", ondelete="CASCADE"))
    state_name: Mapped[str] = mapped_column(String(64), nullable=False)
    is_accepting: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    label: Mapped[str | None] = mapped_column(String(120), nullable=True)

    automaton: Mapped["Automaton"] = relationship(back_populates="states")


class Transition(Base):
    __tablename__ = "transitions"

    transition_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    automaton_id: Mapped[int] = mapped_column(ForeignKey("automata.automaton_id", ondelete="CASCADE"))
    from_state: Mapped[str] = mapped_column(String(64), nullable=False)
    input_symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    to_state: Mapped[str] = mapped_column(String(64), nullable=False)

    automaton: Mapped["Automaton"] = relationship(back_populates="transitions")


class ValidationResult(Base):
    __tablename__ = "validation_results"

    result_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int | None] = mapped_column(
        ForeignKey("therapy_sessions.session_id", ondelete="SET NULL"), nullable=True
    )
    engine_type: Mapped[str] = mapped_column(String(32), nullable=False)
    input_sequence: Mapped[str] = mapped_column(String(255), nullable=False)
    accepted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    session: Mapped["TherapySession | None"] = relationship(back_populates="validation_results")
