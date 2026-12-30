"""Regression tests for database admin table export."""

from pathlib import Path

ALLOWED_TABLE = "controls"
DISALLOWED_TABLE = "sqlite_master"


def _cleanup_export_files(*names):
    for name in names:
        path = Path(name)
        if path.exists():
            path.unlink()


class TestDbAdminTableExport:
    def test_export_allows_known_table(self, client):
        """Allowlisted tables can still be exported."""
        filename = f"{ALLOWED_TABLE}.json"
        _cleanup_export_files(filename)
        try:
            response = client.post(
                "/db_admin/export",
                data={
                    "export_type": "table",
                    "table_name": ALLOWED_TABLE,
                    "file_format": "json",
                },
            )
            assert response.status_code == 200
            assert "attachment" in response.headers.get("Content-Disposition", "")
        finally:
            _cleanup_export_files(filename)

    def test_export_rejects_table_outside_allowlist(self, client):
        """Export must not dump tables that the admin UI does not allow."""
        filename = f"{DISALLOWED_TABLE}.json"
        _cleanup_export_files(filename)
        try:
            response = client.post(
                "/db_admin/export",
                data={
                    "export_type": "table",
                    "table_name": DISALLOWED_TABLE,
                    "file_format": "json",
                },
                follow_redirects=False,
            )
            body = response.get_data(as_text=True)
            assert response.status_code in (302, 400)
            assert "CREATE TABLE" not in body
            assert not Path(filename).exists()
        finally:
            _cleanup_export_files(filename)

    def test_export_rejects_sql_metacharacters_in_table_name(self, client):
        """Table names with SQL metacharacters must be rejected."""
        response = client.post(
            "/db_admin/export",
            data={
                "export_type": "table",
                "table_name": "controls; DROP TABLE controls;--",
                "file_format": "json",
            },
            follow_redirects=False,
        )
        assert response.status_code in (302, 400)
        # The controls table must still be exportable after the rejected payload.
        filename = f"{ALLOWED_TABLE}.json"
        _cleanup_export_files(filename)
        try:
            export = client.post(
                "/db_admin/export",
                data={
                    "export_type": "table",
                    "table_name": ALLOWED_TABLE,
                    "file_format": "json",
                },
            )
            assert export.status_code == 200
        finally:
            _cleanup_export_files(filename)
