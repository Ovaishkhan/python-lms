# Python LMS

Database and REST API foundation for a commercial Python learning platform. This phase deliberately excludes authentication, payments, code execution, video uploads, and frontend work.

## Stack

- Python 3.13+
- FastAPI
- PostgreSQL
- SQLAlchemy 2.x
- Alembic

## Setup

1. Create a PostgreSQL database, such as `python_lms`.
2. Copy `.env.example` to `.env`, then set the database URLs.
3. Create a virtual environment and install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r backend/requirements.txt
   ```

4. Create the schema and start the API:

   ```powershell
   cd backend
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

The API docs are at `http://127.0.0.1:8000/docs`.

## Tests

Create a separate PostgreSQL test database and set `TEST_DATABASE_URL` in `.env`, then run:

```powershell
cd backend
pytest
```

Tests use only the configured test database.

## Optional development seed

Set `DEV_ADMIN_EMAIL` and `DEV_ADMIN_PASSWORD` in `.env`, then run:

```powershell
cd backend
python -m app.seed
```

It adds a development-only admin and a small sample course if absent.
