# AI-Powered Resume & Job Intelligence Platform

A full-stack application that parses a user's resume, stores target job descriptions, compares skills, identifies gaps, and generates transparent recommendations.

> **Current implementation boundary:** this version uses a curated skill catalog and deterministic keyword matching. It does not call an external LLM, understand context semantically, rank candidates for employers, or guarantee hiring outcomes. The matching method and limitations are shown in the product.

## Product capabilities

- User registration, login, logout, and protected pages.
- Per-account ownership of resumes, jobs, and analysis records.
- Upload text-based PDF and TXT resumes (maximum 5 MB).
- Extract readable text and identify skills from a maintained catalog.
- View uploaded resume details and extracted text preview.
- Create, list, view, and delete job descriptions.
- Analyze one saved resume against one saved job.
- Review match percentage, matched skills, missing skills, and suggestions.
- Dashboard metrics, match history, and account profile.

## Frontend pages and browser routes

| Route | Page | User actions |
|---|---|---|
| `/register` | Create account | Create account with name, email, and password |
| `/login` | Sign in | Authenticate and open workspace |
| `/dashboard` | Career overview | View resume/job/analysis totals and recent match reports |
| `/resumes` | My resumes | Browse uploaded files and detected skills |
| `/resumes/upload` | Upload resume | Upload PDF/TXT and extract skills |
| `/resumes/{id}` | Resume details | Review extracted skills and text; delete resume |
| `/jobs` | Job descriptions | Browse saved roles |
| `/jobs/new` | Add job | Enter title, company, required skills, and job description |
| `/jobs/{id}` | Job details | Review requirements and description; delete job |
| `/analyze` | Analyze match | Select a resume and a job, then run comparison |
| `/matches` | Match history | Browse previous analyses |
| `/matches/{id}` | Match report | Review score, matched skills, gaps, and recommendations |
| `/profile` | Profile/settings | View account details and log out |

All pages other than `/login` and `/register` require a valid session.

## End-to-end happy flows

### Registration and login
1. Visitor opens `/register` and submits name, email, and a password of at least eight characters.
2. Backend validates the email uniqueness, hashes the password with PBKDF2-HMAC-SHA256, creates the user, and issues an HTTP-only session cookie.
3. The frontend loads `/api/auth/me` and opens the dashboard.
4. Returning user signs in at `/login`; invalid credentials show an error.

### Resume upload and parsing
1. User opens **My resumes** and selects **Upload resume**.
2. User selects a text-based PDF or TXT file no larger than 5 MB.
3. Backend validates extension and size, extracts text, and rejects unreadable/empty documents.
4. Skill extraction scans the text against the curated skill catalog.
5. Backend stores the resume and detected skills under the signed-in user.
6. Frontend opens the resume details page, showing detected skills and a text preview.

### Job creation and matching
1. User opens **Job descriptions** and adds a target role.
2. User enters job title, company, required skills, and the complete job description.
3. User opens **Analyze match** and selects one of their resumes and one saved job.
4. Backend extracts catalog skills from both sources, combines explicit required skills with job-description skills, and calculates `matched / target * 100`.
5. The report shows the score, matched skills, missing skills, and rule-based suggestions.
6. The analysis is stored in match history and can be reopened later.

### Logout and protected-route behavior
1. User selects **Log out** in the top navigation.
2. Frontend calls `POST /api/auth/logout`.
3. Backend revokes the server-side session and clears the HTTP-only cookie.
4. User returns to `/login`; protected routes redirect to login when no valid session exists.

## Backend API routes

| Method | Endpoint | Authentication | Purpose |
|---|---|---|---|
| GET | `/api/health` | No | Service and analysis mode status |
| POST | `/api/auth/register` | No | Create account and session |
| POST | `/api/auth/login` | No | Authenticate and create session |
| POST | `/api/auth/logout` | Session | Revoke session |
| GET | `/api/auth/me` | Session | Current user |
| GET | `/api/dashboard` | Session | Account-scoped dashboard metrics |
| POST | `/api/resumes` | Session | Upload and parse PDF/TXT |
| GET | `/api/resumes` | Session | List owned resumes |
| GET, DELETE | `/api/resumes/{id}` | Session | View/delete owned resume |
| POST | `/api/jobs` | Session | Save a job description |
| GET | `/api/jobs` | Session | List owned jobs |
| GET, DELETE | `/api/jobs/{id}` | Session | View/delete owned job |
| POST | `/api/matches` | Session | Create resume/job analysis |
| GET | `/api/matches` | Session | List analysis history |
| GET | `/api/matches/{id}` | Session | Detailed analysis report |

## Architecture

```text
Browser (HTML / CSS / JavaScript)
        | same-origin fetch + HTTP-only session cookie
        v
FastAPI routes
        |-- Authentication/session service
        |-- Resume upload and PDF/TXT text extraction
        |-- Skill catalog extraction
        |-- Job description management
        |-- Resume/job matching and recommendations
        v
SQLAlchemy ORM -> SQLite database
```

## Tech stack

- Frontend: HTML5, CSS3, vanilla JavaScript, Fetch API, History API.
- Backend: Python 3.11+, FastAPI, Pydantic, SQLAlchemy, pypdf.
- Database: SQLite.
- Authentication: PBKDF2 password hashing and HTTP-only cookie-backed sessions.
- Testing: Pytest.

## Run locally on macOS

```bash
cd Resume-Job-Intelligence/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install pytest
uvicorn app.main:app --reload --port 8001
```

Open `http://127.0.0.1:8001`. Register, upload a resume, add a job, and run an analysis. API docs are at `http://127.0.0.1:8001/docs`.

Run tests:

```bash
python -m pytest -q
```

## Project structure

```text
Resume-Job-Intelligence/
├── backend/
│   ├── app/
│   │   ├── analyzer.py
│   │   ├── auth.py
│   │   ├── db.py
│   │   ├── main.py
│   │   └── models.py
│   ├── frontend/
│   │   ├── index.html
│   │   ├── style.css
│   │   └── app.js
│   ├── tests/
│   └── requirements.txt
├── docs/
│   ├── architecture.svg
│   └── USER_FLOWS.md
└── README.md
```

## Security and responsible-use notes

This is a local portfolio project. Before production use, add HTTPS/secure cookies, CSRF protection, upload malware scanning, stricter PDF parsing limits, rate limiting, account recovery, migrations, and environment-managed configuration. Treat uploaded resumes as sensitive personal data; use synthetic/demo resumes in public demonstrations. A match score is only a keyword-based estimate and must not be used as an automated hiring decision.

## Planned extensions

1. Add a real LLM-assisted resume/job explanation layer with transparent citations to source text.
2. Improve parsing for DOCX and multi-column PDF layouts.
3. Add configurable skill taxonomies and synonym mapping.
4. Add application tracking, notes, statuses, and reminders.
5. Add exportable PDF reports and test coverage for uploads/auth/ownership.
