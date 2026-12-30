# AGENTS.md

## Stack

- Python 3.12 Flask app (`app.py`) with SQLite (`audit_controls.db`)
- Tests live in `tests/` and run with pytest
- CI gate of record: `.github/workflows/gates-main.yml`

## Commands

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests/ -q
.venv/bin/python -m ruff check app.py db_admin.py tests
```

There is no separate compile/build step. Start the app with `python bulletproof_startup.py` only for local manual checks.

## Rules

- PR-only: never push to `main`, never merge, never deploy
- TDD: write a failing test, fix the root cause, then re-run the full suite
- Do not skip, xfail, delete, or weaken tests
- Never commit secrets, `.env` files, or live credentials
- Do not change infra, DNS, or production secrets
