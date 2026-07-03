# TESTING.md — test suite status

Date: 2026-07-03. All output below is verbatim from commands run on macOS,
Python 3.12.4 in a project venv (`.venv`, gitignored).

## How to run the tests

```bash
/usr/local/bin/python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests/ -q
```

Note: the macOS system `python3` is 3.9.6 and has no Flask installed — running
`python3 -m pytest` against the system interpreter gives misleading results
(tests silently skip or fail to import). Use the venv.

## Baseline (before fixes, system python3.9, 2026-07-03)

```
==================== 50 tests collected, 5 errors in 0.57s =====================
ERROR test_lifewise_app.py            (ModuleNotFoundError: flask)
ERROR test_style_view.py              (ModuleNotFoundError: selenium)
ERROR test_temporal_variation.py      (ModuleNotFoundError: openai — transitive)
ERROR tests/test_app_startup.py       (SyntaxError: `\!=` at line 123)
ERROR tests/test_config.py            (SyntaxError: `\!=` at line 169)
```

## Fixes applied

1. **SyntaxError `\!=`** in `tests/test_config.py` (lines 169, 172) and
   `tests/test_app_startup.py` (line 123): a shell-escaped `\!=` had been
   written into the source. Replaced with `!=`. These were genuine test-file
   defects.
2. **requirements.txt was incomplete.** `import app` requires `pandas`,
   `requests`, `openai`, `PyPDF2`, `python-docx` — none were listed. Added.
   Before the fix, 9 of the 48 `tests/` tests were silently SKIPPED with
   `Could not import Flask app: No module named 'pandas'`.

## Current status (after fixes, venv python3.12)

Real suite (`tests/`):

```
$ .venv/bin/python -m pytest tests/ -q
======================== 48 passed, 1 warning in 1.98s =========================
```

(Baseline for the same suite before fixes: 39 passed, 9 skipped, 2 files
failing to collect.)

## Known remaining issues (documented, not hacked around)

Full-repo collection (`pytest --co` from the repo root) still errored on 8
root-level `test_*.py` files before quarantine:

```
7 x E   ModuleNotFoundError: No module named 'bs4'
1 x E   ModuleNotFoundError: No module named 'selenium'
```

These are **not unit tests**. They are one-off live-server integration scripts
(they `requests.get("http://localhost:5000/...")` at run time and require a
running app instance, BeautifulSoup and/or a Selenium browser). They have been
quarantined to `deprecated/` (see `deprecated/README.md`) rather than fixed,
because:

- installing selenium + a webdriver to keep dead scripts importable is cost
  without benefit;
- their behaviour (poking a hand-started localhost server) does not belong in
  an automated suite;
- per repo policy files are moved, never deleted, so they remain recoverable.

`deprecated/` is excluded from pytest discovery via `norecursedirs` in
`pytest.ini`.

## Expensive / not-yet-written coverage (gaps, flagged not faked)

- No integration tests exercise the Flask routes end-to-end with a seeded
  `audit_controls.db` copy (the old root scripts did this manually against a
  live server). Porting the useful journeys into `tests/` with the Flask test
  client is future work.
- `enhanced_insight_engine.py` / OpenAI paths are untested; any test would need
  the LLM call mocked (no key must ever be required to run the suite).
