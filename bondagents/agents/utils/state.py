"""State helpers shared by bond strategy agents.

The reference TradingAgents project keeps each role as a small factory
function that reads a shared graph state and writes one report field. This
module provides the same lightweight contract for this bond project without
binding the project to one graph framework.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable


PROJECT_ROOT = Path(__file__).resolve().parents[3]


def get_language_instruction() -> str:
    return "\n\n请使用中文输出，保留关键英文指标名，例如 DV01、CTD、IRR、IRS、DR007。"


def get_project_context_from_state(state: dict[str, Any]) -> str:
    topic = state.get("topic", "AI债券投资策略")
    trade_date = state.get("trade_date", "未指定")
    account = state.get("account", "配置盘/交易盘")
    objective = state.get(
        "objective",
        "形成可复核的配置盘和交易盘债券投资策略，服务流动性储备投资运作。",
    )
    return (
        f"课题：{topic}\n"
        f"日期：{trade_date}\n"
        f"账户：{account}\n"
        f"目标：{objective}"
    )


def get_report(state: dict[str, Any], key: str) -> str:
    value = state.get(key, "")
    return "" if value is None else str(value)


def load_text(relative_path: str, max_chars: int = 16000) -> str:
    path = PROJECT_ROOT / relative_path
    if not path.exists():
        return f"<missing file: {relative_path}>"
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    return text[:max_chars]


def render_data_inventory(paths: Iterable[str]) -> str:
    blocks = []
    for relative_path in paths:
        path = PROJECT_ROOT / relative_path
        if not path.exists():
            blocks.append(f"- {relative_path}: 缺失")
            continue
        blocks.append(f"- {relative_path}: {path.stat().st_size} bytes")
    return "\n".join(blocks)


def invoke_llm(llm: Any, prompt: str) -> str:
    """Invoke LangChain-like or simple callable LLMs and return text."""
    if hasattr(llm, "invoke"):
        response = llm.invoke(prompt)
        return getattr(response, "content", str(response))
    if callable(llm):
        return str(llm(prompt))
    raise TypeError("llm must expose invoke(prompt) or be callable")


def append_message(state: dict[str, Any], content: str) -> list[Any]:
    messages = list(state.get("messages", []))
    messages.append(content)
    return messages

