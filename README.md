# Resume Ranking System

A full-stack application for automated resume ranking against job descriptions (JDs), built with:

- Backend: FastAPI + SQLite + machine learning ranking pipeline
- Frontend: React + Vite + Tailwind CSS
- Authentication: JWT-based student/recruiter accounts
- PDF ingestion: PDF parsing + text cleaning + semantic matching

## Features

- Student and recruiter authentication/register/login
- Recruiter-uploaded JDs and resumes
- Student application flow with ranking updates
- Resume scoring and ranking per job posting
- Explainable ranking via model scores and feature breakdowns
- RESTful API endpoints for a web UI

## Repo structure

- `backend/` - Python FastAPI backend
  - `app.py` - API routes and auth middleware
  - `inference/` - ranking, preprocessing, embeddings, and explain logic
  - `db/` - SQLite DB initialisation and connection wrapper
  - `utils/pdf_reader.py` - PDF text extraction
  - `auth/auth.py` - hashing, token generation, JWT verification
  - `services/application_tasks.py` - background ranking updates
  - `uploads/` - runtime uploads for JDs/resumes

- `frontend/` - React client
  - `src/pages` - `Recruiter`, `Student`, `Landing`, auth pages
  - `src/components` - UI components, cards, spinner, toast
  - `src/api.js` - API client wrapper

## Backend setup

1. Install Python dependencies:

```bash
cd backend
python -m pip install -r requirements.txt
```

2. Create `.env` (or copy `.env.example`):

```ini
SECRET_KEY=your_secret_here
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

3. Run backend API server:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

4. The API docs are available at `http://localhost:8000/docs`.

## Frontend setup

1. Install frontend dependencies:

```bash
cd frontend
npm install
```

2. Run development client:

```bash
npm run dev
```

3. Open `http://localhost:5173` in browser.

## API overview

### Auth

- `POST /auth/student/register` - register student
- `POST /auth/student/login` - student login
- `POST /auth/recruiter/register` - register recruiter
- `POST /auth/recruiter/login` - recruiter login
- `GET /auth/me` - get current user (requires `Authorization: Bearer <token>`)

### Student flows (Bearer token required)

- `POST /student/self-check` - evaluate JD & resume PDFs
- `POST /student/self-check/debug` - detail score breakdown
- `POST /student/apply/{job_id}` - upload resume and apply

### Recruiter flows (Bearer token required)

- `POST /recruiter/upload-jd` - upload JD PDF
- `POST /recruiter/upload-resume/{job_id}` - upload resume for ranking
- `GET /recruiter/jds` - list recruiter JDs
- `GET /recruiter/jd/{job_id}/rankings` - view ranked applications

### Shared

- `GET /jds` - list all JDs

## Data model

- `students`, `recruiters`, `job_descriptions`, `resumes`, `applications`
- Applications maintain score, rank, explanation JSON

## Testing

- `backend/tests/test_skill_matching.py`
- `backend/tests/test_resilience.py`

Run tests with your environment test runner (e.g. `pytest backend/tests`).

## Notes

- Database is initialised automatically via `db/database.py` when backend starts.
- Uploaded files stored in `backend/uploads/jds` and `backend/uploads/resumes`.
- For production, replace skeleton secret values, configure persistent DB and HTTPS.
