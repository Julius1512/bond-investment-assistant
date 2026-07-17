from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from bondagents.agents.traders import create_allocation_trader
from bondagents.charts import build_report_charts
from bondagents.llm_client import create_llm_from_env
from bondagents.yield_estimate import build_yield_estimate_markdown


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def run(amount: float) -> Path:
    macro_report = read_text(OUT / "五因素宏观分析师报告_20260716.md")
    if not macro_report:
        raise RuntimeError("缺少 outputs/五因素宏观分析师报告_20260716.md，请先运行 python run_macro_analyst_report.py")

    llm = create_llm_from_env()
    state = {
        "topic": "AI债券投资策略",
        "trade_date": "2026-07-16",
        "account": "自有资金配置盘",
        "objective": "形成国债、地方债、货币基金三元池配置建议",
        "allocation_amount_billion": amount,
        "messages": [],
        "fundamental_report": macro_report,
        "policy_report": macro_report,
        "supply_demand_report": macro_report,
        "funding_report": macro_report,
        "sentiment_report": macro_report,
        "macro_debate_summary": "基于五因素报告，当前定调为震荡；基本面和政策面有支撑，资金面边际扰动，供给数据不足，情绪谨慎。偏多方强调低通胀和政策呵护，偏空方强调供给、税期资金和长端拥挤。综合建议采用流动性分层 + 子弹型策略。",
        "macro_debate_state": {
            "bullish_history": "偏多观点：基本面温和、通胀低位、政策偏稳，利率债底仓配置价值仍在。",
            "bearish_history": "偏空观点：政府债供给、税期资金扰动和期货/基差数据缺失限制久期进攻。",
        },
        "investment_debate_state": {
            "history": "",
            "allocation_history": "",
            "risk_history": "",
            "current_response": "",
            "count": 0,
        },
    }
    result = create_allocation_trader(llm)(state)
    proposal = result["allocation_trade_proposal"]

    amount_token = str(amount).rstrip("0").rstrip(".")
    output = OUT / f"真实LLM配置盘最终策略_{amount_token}亿_快速版.md"
    output.write_text(
        "\n".join(
            [
                f"# 真实 LLM 配置盘最终策略（{amount_token}亿）",
                "",
                f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "",
                "## 图表概览",
                "",
                *build_report_charts(amount, OUT),
                build_yield_estimate_markdown(amount),
                proposal,
            ]
        ),
        encoding="utf-8",
    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--amount", type=float, default=30.0)
    args = parser.parse_args()
    try:
        print(run(args.amount))
    except Exception as exc:
        print(f"Fast trader run failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
