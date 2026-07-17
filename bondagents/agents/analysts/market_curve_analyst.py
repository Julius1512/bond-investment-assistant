from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_market_curve_analyst(llm):
    """Create a curve analyst for government/local-government bond markets."""

    def market_curve_analyst_node(state):
        context = get_project_context_from_state(state)
        curve_data = load_text("data_update_template.csv")
        valuation_data = load_text("derived_data/ifind_bond_valuation_top_holdings_20260714.csv")
        holding_summary = load_text("derived_data/holdings_summary_by_account_asset_tenor.csv")

        prompt = f"""你是债券市场曲线分析师，负责分析国债、地方债收益率曲线和当前持仓券估值。

{context}

【收益率曲线与模板数据】
{curve_data}

【重点持仓券 iFind 中债估值数据】
{valuation_data}

【持仓期限结构】
{holding_summary}

请输出一份市场曲线分析报告，至少包括：
1. 国债曲线水平、斜率、期限性价比。
2. 地方债相对国债利差，以及利差是否足以覆盖流动性折价。
3. 当前配置盘持仓期限结构与市场曲线是否匹配。
4. 对配置盘的期限建议：<=1Y、1-3Y、3-7Y、7-10Y、>10Y。
5. 对交易盘的方向/曲线信号：做多久期、减久期、做陡、做平、仅观察。
6. 数据缺口和需要人工复核的事项。

结尾附一张 Markdown 表格，总结每个期限的判断、机会、风险和建议动作。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "market_curve_report": report}

    return market_curve_analyst_node

