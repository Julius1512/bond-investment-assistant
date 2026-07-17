from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_allocation_analyst(llm):
    """Create an allocation analyst for hold-to-maturity bond portfolios."""

    def allocation_analyst_node(state):
        context = get_project_context_from_state(state)
        strategy = load_text("01_配置盘AI投资策略.md")
        holdings = load_text("derived_data/holdings_20260713_enriched.csv")
        region_summary = load_text("derived_data/local_gov_bond_region_summary.csv")
        limits = load_text("derived_data/risk_limits_key_items.csv")
        valuations = load_text("derived_data/ifind_bond_valuation_top_holdings_20260714.csv")

        prompt = f"""你是配置盘分析师，负责形成持有到期组合建议。配置盘关注稳定票息、到期现金流、融资券源和免税收益率。

{context}

【配置盘策略草案】
{strategy}

【当前持仓明细】
{holdings}

【地方债区域汇总】
{region_summary}

【关键风险限额】
{limits}

【重点持仓券估值】
{valuations}

请输出配置盘组合分析报告：
1. 当前国债/地方债/期限结构是否符合策略定位。
2. 地方债区域集中度是否符合四档地区限额思路。
3. 按免税收益、应税等价收益、流动性、质押价值、区域风险提出推荐权重。
4. 标出需要增配、维持、压降或观察的期限和品种。
5. 标出数据缺口：全量中债估值、质押折扣、成交活跃度、现金流需求等。

结尾附一张 Markdown 表格：品种、期限、当前状态、建议权重、动作、理由、风险。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "allocation_report": report}

    return allocation_analyst_node

