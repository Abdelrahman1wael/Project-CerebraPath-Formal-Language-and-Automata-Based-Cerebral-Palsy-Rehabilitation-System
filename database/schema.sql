-- CerebraPath MySQL Database Schema
-- Matches Section 5 of the Project Specification

CREATE DATABASE IF NOT EXISTS cerebrapath
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE cerebrapath;

CREATE TABLE IF NOT EXISTS patients (
    patient_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_code VARCHAR(32) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    date_of_birth DATE NOT NULL,
    notes TEXT NULL
);

CREATE TABLE IF NOT EXISTS therapists (
    therapist_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    specialization VARCHAR(120) NOT NULL
);

CREATE TABLE IF NOT EXISTS therapy_sessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    session_code VARCHAR(32) NOT NULL UNIQUE,
    patient_id INT NOT NULL,
    therapist_id INT NOT NULL,
    date DATE NOT NULL,
    therapist_approved BOOLEAN NOT NULL DEFAULT FALSE,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (therapist_id) REFERENCES therapists(therapist_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS activities (
    activity_id INT AUTO_INCREMENT PRIMARY KEY,
    activity_name VARCHAR(120) NOT NULL,
    symbol VARCHAR(8) NOT NULL,
    category VARCHAR(64) NOT NULL
);

CREATE TABLE IF NOT EXISTS session_activities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    activity_id INT NOT NULL,
    sequence_number INT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES therapy_sessions(session_id) ON DELETE CASCADE,
    FOREIGN KEY (activity_id) REFERENCES activities(activity_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS automata (
    automaton_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE,
    automaton_type VARCHAR(32) NOT NULL,
    initial_state VARCHAR(64) NOT NULL,
    description TEXT NULL
);

CREATE TABLE IF NOT EXISTS automata_states (
    state_id INT AUTO_INCREMENT PRIMARY KEY,
    automaton_id INT NOT NULL,
    state_name VARCHAR(64) NOT NULL,
    is_accepting BOOLEAN NOT NULL DEFAULT FALSE,
    label VARCHAR(120) NULL,
    FOREIGN KEY (automaton_id) REFERENCES automata(automaton_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS transitions (
    transition_id INT AUTO_INCREMENT PRIMARY KEY,
    automaton_id INT NOT NULL,
    from_state VARCHAR(64) NOT NULL,
    input_symbol VARCHAR(32) NOT NULL,
    to_state VARCHAR(64) NOT NULL,
    FOREIGN KEY (automaton_id) REFERENCES automata(automaton_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS validation_results (
    result_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NULL,
    engine_type VARCHAR(32) NOT NULL,
    input_sequence VARCHAR(255) NOT NULL,
    accepted BOOLEAN NOT NULL,
    explanation TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES therapy_sessions(session_id) ON DELETE SET NULL
);
