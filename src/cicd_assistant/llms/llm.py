"""
Utilities for constructing shared LLM instances.
"""

from __future__ import annotations

import os
from typing import Any, Dict

from langchain_ollama import ChatOllama

from src.cicd_assistant.llms.llm_configs import MODEL_NAME, BASE_URL

# Force localhost traffic to bypass system HTTP proxies, mirroring the previous
# behaviour that avoided macOS proxy interference.
os.environ["NO_PROXY"] = "localhost,127.0.0.1"


def build_default_llm(**overrides: Any) -> ChatOllama:
    """
    Construct a ChatOllama instance with the project defaults.

    Any keyword argument passed in overrides the default configuration so callers
    can tweak the temperature or swap the model when required.
    """
    config: Dict[str, Any] = {
        "model": MODEL_NAME,
        "temperature": 0,
        "base_url": BASE_URL,
    }
    config.update(overrides)
    return ChatOllama(**config)
