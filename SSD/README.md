# TODO-vibe (SSD)

Small Todo API service used by the TODO-vibe project. Implements a minimal Todos API (create, list, complete, delete) and follows the openspec in `SSD/openspec/specs/todos/specs.md`.

Setup (Windows / PowerShell):

```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run (development):

```powershell
# default runs with sqlite ./dev.db
$env:DATABASE_URL = "sqlite:///./dev.db"
uvicorn app.main:app --reload
```

Run (with Postgres):

```powershell
$env:DATABASE_URL = "postgresql://user:pass@localhost:5432/tododb"
uvicorn app.main:app --reload
```

Tests:

```powershell
python -m pytest -q
```

Notes:
- Database is configurable via `DATABASE_URL`. The default value in code is SQLite for convenience.
- Migrations are not yet implemented; tables are created at startup via SQLAlchemy in `app/main.py`.

Docker (Postgres + app):

```powershell
docker-compose up --build
```

This starts a Postgres database and the FastAPI app on port 8000.

