"""Regression tests for the deprecated simple_test_app Flask secret configuration."""

import importlib.util
from pathlib import Path

SIMPLE_APP_PATH = (
    Path(__file__).resolve().parent.parent / "deprecated" / "simple_test_app.py"
)


def _load_simple_app():
    spec = importlib.util.spec_from_file_location(
        "deprecated_simple_test_app", SIMPLE_APP_PATH
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestSimpleTestAppSecret:
    def test_secret_key_loaded_from_env(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", "env-secret-from-test")
        module = _load_simple_app()
        assert module.app.secret_key == "env-secret-from-test"

    def test_secret_key_not_hardcoded_in_source(self):
        source = SIMPLE_APP_PATH.read_text(encoding="utf-8")
        assignment_lines = [
            line.strip()
            for line in source.splitlines()
            if line.strip().startswith("app.secret_key")
        ]
        assert assignment_lines, "simple_test_app.py does not assign app.secret_key"
        for stripped in assignment_lines:
            rhs = stripped.split("=", 1)[1].strip()
            assert not rhs.startswith(
                ("'", '"')
            ), "app.secret_key must not be a hardcoded literal"
            assert (
                "os.environ" in stripped or "os.getenv" in stripped
            ), "app.secret_key must be loaded from an environment variable"
