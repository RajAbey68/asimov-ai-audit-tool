"""
Env-driven LLM routing configuration (P7 cost tiering).

Every LLM call site reads its endpoint/model/key through get_llm_settings()
instead of hardcoding OpenAI + gpt-4o. Defaults preserve the pre-existing
behaviour exactly, so with no env vars set nothing changes.

Environment variables:
    LLM_BASE_URL     OpenAI-compatible base URL.
                     Default: https://api.openai.com/v1
                     DeepSeek: https://api.deepseek.com
    LLM_MODEL        Model name. Default: gpt-4o  (DeepSeek: deepseek-chat)
    LLM_API_KEY_ENV  NAME of the env var holding the API key.
                     Default: OPENAI_API_KEY  (DeepSeek: DEEPSEEK_API_KEY)

The key itself is never stored in this module, never logged, and never
committed — only the *name* of the variable is configurable.
"""

import os
from dataclasses import dataclass

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o"
DEFAULT_KEY_ENV = "OPENAI_API_KEY"


@dataclass(frozen=True)
class LLMSettings:
    base_url: str
    model: str
    api_key_env: str

    @property
    def api_key(self):
        """API key read from the configured env var; None if unset."""
        return os.environ.get(self.api_key_env)

    @property
    def chat_completions_url(self):
        """Full chat-completions URL for raw HTTP callers."""
        return self.base_url.rstrip("/") + "/chat/completions"


def get_llm_settings():
    """Read LLM routing settings from the environment at call time."""
    return LLMSettings(
        base_url=os.environ.get("LLM_BASE_URL", DEFAULT_BASE_URL),
        model=os.environ.get("LLM_MODEL", DEFAULT_MODEL),
        api_key_env=os.environ.get("LLM_API_KEY_ENV", DEFAULT_KEY_ENV),
    )


def get_llm_client():
    """OpenAI-SDK client pointed at the configured endpoint.

    Import is deferred so importing this module never requires the openai
    package or an API key.
    """
    from openai import OpenAI

    settings = get_llm_settings()
    return OpenAI(api_key=settings.api_key, base_url=settings.base_url)
