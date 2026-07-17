from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _section(lines: list[str], title: str, body: Any) -> None:
    content = _text(body)
    if not content:
        content = "本轮未生成该部分内容。"
    lines.extend([title, "", content, ""])


def build_researcher_insight_report(state: dict[str, Any]) -> str:
    """Render standalone researcher insight output from the shared agent state."""

    trade_date = _text(state.get("trade_date"))
    amount = state.get("allocation_amount_billion", "")
    macro_debate_state = state.get("macro_debate_state", {}) or {}
    investment_debate_state = state.get("investment_debate_state", {}) or {}

    lines: list[str] = [
        f"# 研究员洞察报告（{trade_date}）",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"配置资金规模：{amount} 亿元" if amount != "" else "配置资金规模：未指定",
        "",
        "说明：本报告单独汇总研究员 Agent 的多空辩论、配置论证与风险约束观点，便于在最终交易建议之外独立复核研究过程。",
        "",
    ]

    _section(lines, "## 一、偏多宏观研究员洞察", macro_debate_state.get("bullish_history"))
    _section(lines, "## 二、偏空宏观研究员洞察", macro_debate_state.get("bearish_history"))
    _section(lines, "## 三、宏观辩论主持人与市场洞察总结", state.get("macro_debate_summary") or macro_debate_state.get("summary"))
    _section(lines, "## 四、配置支持方研究员洞察", investment_debate_state.get("allocation_history"))
    _section(lines, "## 五、风险约束方研究员洞察", investment_debate_state.get("risk_history"))
    _section(lines, "## 六、研究员完整辩论轨迹", investment_debate_state.get("history"))

    return "\n".join(lines).rstrip() + "\n"


def write_researcher_insight_report(state: dict[str, Any], output_dir: Path) -> Path:
    output_dir.mkdir(exist_ok=True)
    trade_date = _text(state.get("trade_date")) or datetime.now().strftime("%Y-%m-%d")
    date_token = trade_date.replace("-", "")
    amount = state.get("allocation_amount_billion", "")
    amount_token = str(amount).rstrip("0").rstrip(".") if amount != "" else "未指定"
    output = output_dir / f"研究员洞察报告_{date_token}_{amount_token}亿.md"
    output.write_text(build_researcher_insight_report(state), encoding="utf-8")
    return output
