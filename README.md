# CareerTrack — Job Application Tracker
A local mini project for the GenAI & Agentic AI program. Frontend, FastAPI and PostgreSQL are separate services. No real personal data is needed.
## Windows setup
Already installed dependencies? Keep your existing pyproject.toml and uv.lock. This archive is designed to be extracted directly into that project folder. Install any missing packages using:
```powershell
uv add fastapi uvicorn sqlalchemy "psycopg[binary]" pydantic-settings python-multipart alembic pypdf
uv add --dev httpx reportlab pillow
```
In pgAdmin connect to installed PostgreSQL, open Query Tool on the existing postgres database and run CREATE DATABASE job_tracker_db; as a standalone statement outside a transaction. If the DB exists, do not recreate it.
```powershell
Copy-Item .env.example .env
notepad .env
```
Enter your actual local PostgreSQL username/password and port if different. Never commit .env; .gitignore protects it. Local demo uses the postgres account by default; production should use a restricted role.
```powershell
uv run alembic upgrade head
uv run uvicorn backend.main:app --host 127.0.0.1 --port 8002
```
Keep terminal open. Check http://127.0.0.1:8002/health and http://127.0.0.1:8002/docs.
Open a second terminal at the project root:
```powershell
uv run python -m http.server 5500 --bind 127.0.0.1 --directory frontend
```
Open http://127.0.0.1:5500. Only visit locally.
## Test data
The bundle includes 20 fictional PDF resumes, a CSV of 30 applications, 10 JDs and invalid file tests. To regenerate (including the oversized PDF if omitted by Git):
```powershell
uv run python scripts/generate_test_data.py
```
To optionally populate 30 fake applications using the running API:
```powershell
uv run python scripts/seed_demo.py
```
This skips existing company names to avoid duplicate seeding. It is a demo loader, not a general CSV import feature.
## Testing
With backend running and frontend open, run three times from a separate terminal:
```powershell
uv run python -m unittest discover -s tests -v
```
Tests create and remove their own records; don't run seed or modify dashboard counts concurrently. See TESTING.md for manual UI/pgAdmin tests. Test results are not pre-filled.
## Request flow (draft — rewrite in your own words before submission)
The user enters a company and role into the browser form. JS fetch sends a POST request with JSON to port 8002. FastAPI matches the route and Pydantic validates it. SQLAlchemy translates the database operation into parameterized SQL using Psycopg. PostgreSQL stores the record and returns a generated ID. FastAPI sends JSON with 201 Created; the frontend reloads the records and dashboard. Resume upload is a separate multipart POST; the file is verified and saved using a UUID, while PostgreSQL stores its filename. A failed resume upload leaves the saved application available to retry.
## Git and GitHub
Inspect git status before committing. Never include .env, .venv, real resumes or actual uploads; the generated test data are fictional. Oversized test PDF is generated locally and ignored by Git.
```powershell
git init
git add .
git status
git commit -m "Build CareerTrack job application tracker"
git branch -M main
```
Create an empty private GitHub repository named job-application-tracker. Copy its HTTPS URL, run git remote add origin YOUR_REPO_URL and git push -u origin main. If Git prompts for identity use your own name/email. Share with your instructor as requested.
## Limitations
Local single-user demo only: no authentication, malware scanning, production deployment, or AI feature. No crash-safe transaction across file system and database. No actual job sites contacted. Code, design and tests are prepared; local PostgreSQL and browser tests must be verified before declaring the assignment complete.
