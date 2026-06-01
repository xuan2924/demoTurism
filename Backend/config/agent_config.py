from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().with_name(".env")
load_dotenv(ENV_PATH)


def _read_str(*names: str, default: str = "") -> str:
    for name in names:
        value = os.getenv(name)
        if value is not None and value.strip():
            return value.strip()
    return default


LLM_API_BASE_URL = _read_str("LLM_API_BASE_URL", "OPENAI_BASE_URL", default="https://api.openai.com/v1").rstrip("/")
LLM_API_KEY = _read_str("LLM_API_KEY", "OPENAI_API_KEY")
LLM_MODEL = _read_str("LLM_MODEL", default="gpt-4o-mini")
LLM_TIMEOUT_SECONDS = int(_read_str("LLM_TIMEOUT_SECONDS", default="30"))

AUDIO_MODEL = _read_str("AUDIO_MODEL", default="mimo-v2.5")
