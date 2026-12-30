"""Regression tests for Flask session secret configuration."""

import os
from pathlib import Path


class TestFlaskSecretKey:
    def test_app_secret_key_matches_config(self, app):
        """The running app must use Config/SECRET_KEY, not a source literal."""
        from config import Config

        expected = os.environ.get("SECRET_KEY") or Config.SECRET_KEY
        if app.secret_key != expected:
            raise AssertionError(
                "Flask app.secret_key is not loaded from SECRET_KEY or Config.SECRET_KEY"
            )

    def test_app_py_does_not_assign_secret_key_literal(self):
        """app.py must not hardcode the Flask secret_key assignment."""
        source = Path("app.py").read_text(encoding="utf-8")
        assignment_lines = [
            line.strip()
            for line in source.splitlines()
            if line.strip().startswith("app.secret_key")
        ]
        if not assignment_lines:
            raise AssertionError("app.py does not assign app.secret_key")
        for stripped in assignment_lines:
            rhs = stripped.split("=", 1)[1].strip()
            assigned_literal = rhs.startswith(("'", '"'))
            uses_config = "os.environ" in stripped or "Config" in stripped
            if assigned_literal or not uses_config:
                raise AssertionError(
                    "app.secret_key must be loaded from the environment or Config"
                )
