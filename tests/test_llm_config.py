"""
Tests for env-driven LLM routing config (llm_config.py).

P7 cost tiering: the model/endpoint must be configurable via environment
(LLM_BASE_URL, LLM_MODEL, LLM_API_KEY_ENV) so an OpenAI-compatible provider
(e.g. DeepSeek at https://api.deepseek.com) can be used without code changes.
Defaults must preserve the existing OpenAI gpt-4o behaviour exactly.
"""

import pytest

from llm_config import get_llm_settings, DEFAULT_BASE_URL, DEFAULT_MODEL, DEFAULT_KEY_ENV


class TestDefaultsPreserveCurrentBehaviour:
    def test_default_base_url_is_openai(self, monkeypatch):
        monkeypatch.delenv("LLM_BASE_URL", raising=False)
        assert get_llm_settings().base_url == "https://api.openai.com/v1"

    def test_default_model_is_gpt4o(self, monkeypatch):
        monkeypatch.delenv("LLM_MODEL", raising=False)
        assert get_llm_settings().model == "gpt-4o"

    def test_default_key_env_is_openai(self, monkeypatch):
        monkeypatch.delenv("LLM_API_KEY_ENV", raising=False)
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-not-a-real-key")
        s = get_llm_settings()
        assert s.api_key == "sk-test-not-a-real-key"

    def test_missing_key_yields_none_not_exception(self, monkeypatch):
        monkeypatch.delenv("LLM_API_KEY_ENV", raising=False)
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        assert get_llm_settings().api_key is None


class TestEnvOverrides:
    def test_deepseek_endpoint_without_code_changes(self, monkeypatch):
        monkeypatch.setenv("LLM_BASE_URL", "https://api.deepseek.com")
        monkeypatch.setenv("LLM_MODEL", "deepseek-chat")
        monkeypatch.setenv("LLM_API_KEY_ENV", "DEEPSEEK_API_KEY")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-ds-test-not-real")
        s = get_llm_settings()
        assert s.base_url == "https://api.deepseek.com"
        assert s.model == "deepseek-chat"
        assert s.api_key == "sk-ds-test-not-real"

    def test_settings_read_at_call_time_not_import_time(self, monkeypatch):
        monkeypatch.setenv("LLM_MODEL", "model-a")
        assert get_llm_settings().model == "model-a"
        monkeypatch.setenv("LLM_MODEL", "model-b")
        assert get_llm_settings().model == "model-b"

    def test_chat_completions_url_joins_cleanly(self, monkeypatch):
        monkeypatch.setenv("LLM_BASE_URL", "https://api.deepseek.com/")
        s = get_llm_settings()
        assert s.chat_completions_url == "https://api.deepseek.com/chat/completions"
        monkeypatch.setenv("LLM_BASE_URL", "https://api.openai.com/v1")
        s = get_llm_settings()
        assert s.chat_completions_url == "https://api.openai.com/v1/chat/completions"


class TestModuleConstants:
    def test_exported_defaults(self):
        assert DEFAULT_BASE_URL == "https://api.openai.com/v1"
        assert DEFAULT_MODEL == "gpt-4o"
        assert DEFAULT_KEY_ENV == "OPENAI_API_KEY"
