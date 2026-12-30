"""Regression tests for missing audit-session handling."""


MISSING_SESSION_ID = "missing-session-for-regression-test"


class TestMissingAuditSession:
    def test_unknown_session_question_redirects_home(self, client):
        """A missing audit session must redirect instead of raising HTTP 500."""
        response = client.get(
            f"/audit/{MISSING_SESSION_ID}/question/0",
            follow_redirects=False,
        )
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/")
