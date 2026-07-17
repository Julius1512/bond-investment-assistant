from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from bondagents.agents.analysts import (
    create_fundamental_analyst,
    create_funding_analyst,
    create_policy_analyst,
    create_sentiment_analyst,
    create_supply_demand_analyst,
)
from bondagents.agents.researchers import (
    create_allocation_researcher,
    create_bearish_macro_researcher,
    create_bullish_macro_researcher,
    create_macro_debate_moderator,
    create_risk_researcher,
)
from bondagents.agents.traders import create_allocation_trader
from bondagents.charts import build_report_charts
from bondagents.llm_client import create_llm_from_env
from bondagents.reporting import write_researcher_insight_report
from bondagents.yield_estimate import build_yield_estimate_markdown


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)


def initial_state(amount: float = 30.0) -> dict:
    return {
        "topic": "AI债券投资策略",
        "trade_date": "2026-07-16",
        "account": "自有资金配置盘",
        "objective": "基于五因素宏观研究和多空辩论，形成国债、地方债、货币基金三元池配置建议",
        "allocation_amount_billion": amount,
        "messages": [],
        "macro_debate_state": {
            "history": "",
            "bullish_history": "",
            "bearish_history": "",
            "current_response": "",
            "count": 0,
        },
        "investment_debate_state": {
            "history": "",
            "allocation_history": "",
            "risk_history": "",
            "current_response": "",
            "count": 0,
        },
    }


def run(amount: float = 30.0) -> dict:
    llm = create_llm_from_env()
    state = initial_state(amount=amount)

    analyst_factories = [
        create_fundamental_analyst,
        create_policy_analyst,
        create_supply_demand_analyst,
        create_funding_analyst,
        create_sentiment_analyst,
    ]
    analyst_input = dict(state)
    with ThreadPoolExecutor(max_workers=len(analyst_factories)) as executor:
        futures = [executor.submit(factory(llm), analyst_input) for factory in analyst_factories]
        for future in as_completed(futures):
            state.update(future.result())

    state.update(create_bullish_macro_researcher(llm)(state))
    state.update(create_bearish_macro_researcher(llm)(state))
    state.update(create_bullish_macro_researcher(llm)(state))
    state.update(create_macro_debate_moderator(llm)(state))

    state.update(create_allocation_researcher(llm)(state))
    state.update(create_risk_researcher(llm)(state))
    state.update(create_allocation_trader(llm)(state))

    return state


def write_report(state: dict) -> Path:
    date_token = state.get("trade_date", datetime.now().strftime("%Y-%m-%d")).replace("-", "")
    amount = float(state.get("allocation_amount_billion", 30.0))
    amount_token = str(amount).rstrip("0").rstrip(".")
    output = OUT / f"真实LLM配置盘建议_{date_token}_{amount_token}亿.md"
    lines = [
        f"# 真实 LLM 配置盘建议（{state.get('trade_date', '')}）",
        "",
        f"输入资金规模：{amount_token} 亿元",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 图表概览",
        "",
        *build_report_charts(amount, OUT),
        build_yield_estimate_markdown(amount),
        "## 一、分析师报告",
        "",
        "### 1. 基本面",
        state.get("fundamental_report", ""),
        "",
        "### 2. 政策面",
        state.get("policy_report", ""),
        "",
        "### 3. 供求面",
        state.get("supply_demand_report", ""),
        "",
        "### 4. 资金面",
        state.get("funding_report", ""),
        "",
        "### 5. 情绪面",
        state.get("sentiment_report", ""),
        "",
        "## 二、宏观多空辩论总结",
        "",
        state.get("macro_debate_summary", ""),
        "",
        "## 三、配置盘交易员最终建议",
        "",
        state.get("allocation_trade_proposal", ""),
    ]
    output.write_text("\n".join(lines), encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Run BondAgents with real LLM.")
    parser.add_argument("--amount", type=float, default=30.0, help="新增配置资金规模，单位：亿元")
    args = parser.parse_args()
    try:
        state = run(amount=args.amount)
        path = write_report(state)
        researcher_path = write_researcher_insight_report(state, OUT)
    except Exception as exc:
        print(f"BondAgents real LLM run failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    print(path)
    print(researcher_path)


if __name__ == "__main__":
    main()
