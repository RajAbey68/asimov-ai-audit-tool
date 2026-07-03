"""
Idempotent, additive schema migrations for audit_controls.db.

Adds provenance columns to the control-catalogue tables and a retention
column to every table that holds client data.

Rules (owner policy):
- every ALTER TABLE is wrapped in try/except: the column may already exist,
  and the migration must be safe to run any number of times;
- columns are only ever ADDED — never dropped, never renamed.

Usage:
    from migrations import run_migrations
    run_migrations()                     # default: audit_controls.db
    run_migrations("/path/to/other.db")
"""

import sqlite3

DEFAULT_DB = "audit_controls.db"

# Control-catalogue tables: where did each control's requirement come from,
# which framework version, and when was that provenance last verified.
PROVENANCE_TABLES = ("controls", "controls_updated")
PROVENANCE_COLUMNS = {
    "framework_version": "TEXT",
    "source_url": "TEXT",
    "provenance_verified_date": "TEXT",
}

# Tables holding client data (audit sessions, responses, uploaded evidence):
# retention_expiry is an ISO-8601 date after which the row is due for deletion
# under the retention policy (see docs/DPIA.md).
RETENTION_TABLES = (
    "audit_sessions",
    "better_audit_sessions",
    "audit_responses",
    "responses",
    "evidence_files",
    "evidence_urls",
)
RETENTION_COLUMNS = {"retention_expiry": "TEXT"}


def _add_column(conn, table, column, decl):
    """ALTER TABLE ... ADD COLUMN, tolerating pre-existing columns/tables."""
    try:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
    except sqlite3.OperationalError:
        # column already exists, or the table is absent in an older DB copy —
        # both are fine: the migration is additive and idempotent.
        pass


def run_migrations(db_path=DEFAULT_DB):
    """Apply all additive migrations to db_path. Safe to run repeatedly."""
    conn = sqlite3.connect(db_path)
    try:
        for table in PROVENANCE_TABLES:
            for column, decl in PROVENANCE_COLUMNS.items():
                _add_column(conn, table, column, decl)
        for table in RETENTION_TABLES:
            for column, decl in RETENTION_COLUMNS.items():
                _add_column(conn, table, column, decl)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DB
    run_migrations(path)
    print(f"Migrations applied to {path}")
