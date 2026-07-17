from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class LLMResponse:
    content: str


def load_dotenv(path: str | Path = ".env") -> None:
    """Load simple KEY=VALUE pairs without requiring python-dotenv."""
    env_path = Path(path)
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


class OpenAICompatibleLLM:
    """Minimal OpenAI-compatible chat client exposing invoke(prompt)."""

    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str = "https://api.openai.com/v1",
        temperature: float = 0.2,
        timeout: int = 120,
        max_tokens: int | None = None,
    ) -> None:
        self.model = model
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature
        self.timeout = timeout
        self.max_tokens = max_tokens

    def invoke(self, prompt: str) -> LLMResponse:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "你是严谨的中文债券投研助手。回答必须基于输入数据，明确数据缺口，不编造事实。",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": self.temperature,
        }
        if self.max_tokens is not None:
            payload["max_tokens"] = self.max_tokens

        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                **({"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}),
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"LLM HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"LLM request failed: {exc.reason}") from exc

        data = json.loads(raw)
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"Unexpected LLM response: {raw[:1000]}") from exc
        return LLMResponse(content=content or "")


def create_llm_from_env() -> OpenAICompatibleLLM:
    """Create an LLM from .env / environment variables.

    Supported variables:
    - OPENAI_API_KEY or BONDAGENTS_LLM_API_KEY
    - OPENAI_BASE_URL or BONDAGENTS_LLM_BASE_URL
    - OPENAI_MODEL or BONDAGENTS_LLM_MODEL, default: deepseek-v4-pro
    - BONDAGENTS_LLM_TEMPERATURE
    - BONDAGENTS_LLM_TIMEOUT
    - BONDAGENTS_LLM_MAX_TOKENS
    """
    load_dotenv()
    api_key = os.getenv("BONDAGENTS_LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = (
        os.getenv("BONDAGENTS_LLM_BASE_URL")
        or os.getenv("OPENAI_BASE_URL")
        or "https://api.deepseek.com/v1"
    )
    model = os.getenv("BONDAGENTS_LLM_MODEL") or os.getenv("OPENAI_MODEL") or "deepseek-v4-pro"
    temperature = float(os.getenv("BONDAGENTS_LLM_TEMPERATURE", "0.2"))
    timeout = int(os.getenv("BONDAGENTS_LLM_TIMEOUT", "120"))
    max_tokens_raw = os.getenv("BONDAGENTS_LLM_MAX_TOKENS")
    max_tokens = int(max_tokens_raw) if max_tokens_raw else None
    return OpenAICompatibleLLM(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
        timeout=timeout,
        max_tokens=max_tokens,
    )
