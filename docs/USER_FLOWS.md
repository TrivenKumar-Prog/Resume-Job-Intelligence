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

