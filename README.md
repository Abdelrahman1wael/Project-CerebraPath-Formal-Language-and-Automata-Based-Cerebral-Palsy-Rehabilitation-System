# CerebraPath — Theory of Computation Laboratory

CerebraPath is an educational software system that applies **Theory of Computation** concepts (Finite Automata, DFA, NFA, DFA Minimization, Regular Expressions, Context-Free Grammars, Parse Trees, Ambiguity, Pushdown Automata, Turing Machines, Universal Turing Machines, Decidability, and Computational Complexity) to model, validate, and simulate cerebral palsy rehabilitation session workflows.

> **Educational Disclaimer:** CerebraPath is an educational computational model only. It is **not** a medical diagnostic or treatment-decision system. Any generated rehabilitation plans must be reviewed and approved by a qualified therapist.

## Architecture

- **Backend (`backend/`)**: Python 3.12 + FastAPI + SQLAlchemy ORM + Pytest
- **Frontend (`frontend/`)**: React 18 + Vite + Mermaid diagrams
- **Database (`database/`)**: SQLAlchemy ORM supporting SQLite (zero-config local default) and MySQL (`database/schema.sql`)

## Quick Start

### 1. Backend (FastAPI + Pytest)

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

API documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

### 3. Optional MySQL Configuration

1. Run `database/schema.sql` on your MySQL server.
2. Copy `backend/.env.example` to `backend/.env` and set:
   ```env
   DATABASE_URL=mysql+pymysql://root:password@localhost:3306/cerebrapath
   ```
