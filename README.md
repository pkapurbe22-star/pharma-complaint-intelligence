# AIVOA Complaint Intelligence

An AI-assisted customer complaint workspace for pharmaceutical API/FDF quality teams. It models the first stages of a QMS complaint process: intake, traceability, risk triage, investigation hand-off, and CAPA-oriented next steps.

## What is implemented

- React + Redux Toolkit complaint queue and responsive review workspace
- Complaint intake form with product, customer, batch, source, country, and narrative fields
- FastAPI REST API with SQLAlchemy persistence; PostgreSQL is the production target and SQLite is the zero-setup demo default
- LangGraph workflow: `assess_risk → classify → enrich`
- AI output made visible to the reviewer: severity rationale, classification, completeness guidance, summary, and CAPA recommendation
- Seeded pharmaceutical examples so the demo begins with a realistic queue

## QMS product decisions

Customer complaints are controlled quality records, not ordinary support tickets. The UI foregrounds batch/lot traceability, source, received date, product, severity, workflow state, and the original complaint narrative. AI supports triage; it does not close a case or determine final root cause. A quality reviewer remains responsible for the investigation, records review, and CAPA decision.

## Architecture

### Target system architecture

This diagram shows the full intended architecture, including planned services (auth, OCR, file storage, notifications, reports) described in [Next production steps](#next-production-steps).

![AIVOA Architecture Diagram](docs/architecture-diagram.png)

### What's actually running in this build

```text
React + Redux UI  →  FastAPI API  →  SQLAlchemy → PostgreSQL
                         ↓
                 LangGraph triage workflow
               risk → category → completeness/CAPA
                         ↓
              Groq gemma2-9b-it (production node)
```

The local implementation makes the LangGraph nodes deterministic, so reviewers can run the project without secrets and see stable triage behaviour. `GROQ_API_KEY` and `GROQ_MODEL=gemma2-9b-it` are provided in `.env.example` for adding a structured Groq decision node at deployment time.

## Run locally

Prerequisites: Python 3.11+, Node 20+, and optionally PostgreSQL 15+.

```bash
# terminal 1
cd backend
python -m venv .venv
.venv/Scripts/activate             # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload

# terminal 2
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The backend API docs are at `http://localhost:8000/docs`.

For PostgreSQL, set `DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/aivoa_complaints` in `backend/.env` before starting the API.

## Demo script

1. Open the seeded queue and point out case status, severity, batch, and source.
2. Open the packaging-defect complaint and select **Run AI analysis**.
3. Explain the LangGraph nodes and reviewer-visible risk rationale.
4. Create a new case through **New complaint** and show it entering the queue.
5. Use `http://localhost:8000/docs` to show the API contracts and code flow.

## Next production steps

- Add authenticated roles, immutable audit events, e-signatures, attachments/OCR, and validated record retention.
- Add a Groq structured-output node with prompt/version persistence and human approval gates.
- Compare new narratives against historical embeddings for duplicate detection.
- Integrate batch records, ERP, LIMS, and CAPA systems.
