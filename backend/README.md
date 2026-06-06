# Backend (FastAPI)

## Run

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Test

```bash
pytest
```

## Persistence

- User accounts and current feature data are stored in a local SQLite database at `backend/data/mywell.db`.
- This includes:
  - auth users
  - mood entries
  - stress assessments
  - habit check-ins
  - gamification state
- If you want to reset all local app data during development, delete that file and restart the API.

## Structure

- `app/main.py` - API entrypoint
- `app/core/` - settings and security
- `app/api/v1/` - versioned REST routers
- `app/schemas/` - Pydantic request/response models
- `app/services/` - Firebase, persistence, and AI integration services
- `tests/` - API smoke tests

