from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_derivatives_analyst(llm):
    """Create a derivatives analyst for futures, IRS and bond lending signals."""

    def derivatives_analyst_node(state):
        context = get_project_context_from_state(state)
        trading_strategy = load_text("02_交易盘AI投资策略.md")
        futures_available = load_text("derived_data/ifind_bond_futures_available_20260714.csv")
        futures_raw = load_text("derived_data/ifind_bond_futures_basis_raw_20260714.csv")
        retry_raw = load_text("derived_data/ifind_irs_futures_retry_raw_20260714.csv")
        signal_template = load_text("trading_signal_daily_template.csv")

        prompt = f"""你是衍生品和相对价值分析师，负责国债期货、IRS、债券借贷和基差策略。

{context}

【交易盘策略框架】
{trading_strategy}

【iFind 可用国债期货行情】
{futures_available}

【国债期货基差/CTD/IRR 原始查询】
{futures_raw}

【IRS 与期货二次查询原始返回】
{retry_raw}

【交易信号日报模板】
{signal_template}

请输出衍生品分析报告：
1. 明确哪些期货/IRS数据可用，哪些不可用。
2. 对国债期货基差、CTD、IRR、净基差给出数据缺口和补数路径。
3. 对 IRS 相对价值说明需要哪些期限曲线和 Swap Spread。
4. 在数据不足情况下，哪些交易只能保持观察，不能给出入场建议。
5. 给出交易盘日报中应如何记录“弱信号/待补数”。

结尾附一张 Markdown 表格：策略、可用数据、缺失数据、当前信号、下一步。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "derivatives_report": report}

    return derivatives_analyst_node

