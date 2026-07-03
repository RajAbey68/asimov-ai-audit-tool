"""
Tests for the idempotent provenance/retention schema migration (migrations.py).

Owner rules baked in:
- every ALTER TABLE wrapped in try/except (column may already exist)
- never drop or rename columns
- running the migration twice must not throw
"""

import sqlite3

import pytest

from migrations import run_migrations, PROVENANCE_COLUMNS, RETENTION_TABLES


def _make_min_schema(path):
    """Create a minimal copy of the production schema (tables only)."""
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE controls (
            id INTEGER PRIMARY KEY, control_name TEXT, category TEXT,
            framework TEXT, explainability TEXT, description TEXT,
            evidence TEXT, risk_level TEXT
        );
        CREATE TABLE controls_updated (
            id INTEGER PRIMARY KEY, control_name TEXT, category TEXT,
            framework TEXT, explainability TEXT, description TEXT,
            evidence TEXT, risk_level TEXT, life_wise_prompt TEXT,
            enhanced_insight TEXT
        );
        CREATE TABLE audit_sessions (session_id TEXT PRIMARY KEY, session_name TEXT);
        CREATE TABLE better_audit_sessions (session_id TEXT PRIMARY KEY, session_name TEXT);
        CREATE TABLE audit_responses (id INTEGER PRIMARY KEY, session_id TEXT, evidence TEXT);
        CREATE TABLE responses (id INTEGER PRIMARY KEY, session_id TEXT, reference_text TEXT);
        CREATE TABLE evidence_files (id INTEGER PRIMARY KEY, response_id INTEGER, file_path TEXT);
        CREATE TABLE evidence_urls (id INTEGER PRIMARY KEY, response_id INTEGER, url TEXT);
        """
    )
    conn.commit()
    conn.close()


def _columns(path, table):
    conn = sqlite3.connect(path)
    cols = [row[1] for row in conn.execute(f"PRAGMA table_info({table})")]
    conn.close()
    return cols


@pytest.fixture
def db_path(temp_db):
    _make_min_schema(temp_db)
    return temp_db


class TestProvenanceColumns:
    def test_controls_gains_provenance_columns(self, db_path):
        run_migrations(db_path)
        for table in ("controls", "controls_updated"):
            cols = _columns(db_path, table)
            for col in ("framework_version", "source_url", "provenance_verified_date"):
                assert col in cols, f"{table} missing {col}"

    def test_client_data_tables_gain_retention_expiry(self, db_path):
        run_migrations(db_path)
        for table in RETENTION_TABLES:
            assert "retention_expiry" in _columns(db_path, table), table

    def test_existing_columns_untouched(self, db_path):
        before = _columns(db_path, "controls")
        run_migrations(db_path)
        after = _columns(db_path, "controls")
        # never drop or rename: every original column still present, same order
        assert after[: len(before)] == before


class TestIdempotency:
    def test_migration_runs_twice_without_throwing(self, db_path):
        run_migrations(db_path)
        run_migrations(db_path)  # must not raise
        assert _columns(db_path, "controls").count("framework_version") == 1

    def test_migration_tolerates_missing_table(self, db_path):
        conn = sqlite3.connect(db_path)
        conn.execute("DROP TABLE evidence_urls")  # simulate older DB
        conn.commit()
        conn.close()
        run_migrations(db_path)  # must not raise

    def test_provenance_column_spec_is_text(self):
        assert all(decl == "TEXT" for decl in PROVENANCE_COLUMNS.values())
