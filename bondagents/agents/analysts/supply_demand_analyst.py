from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_supply_demand_analyst(llm):
    """Create a supply-demand analyst for issuance, holdings and liquidity supply."""

    def supply_demand_analyst_node(state):
        context = get_project_context_from_state(state)
        holdings = load_text("derived_data/holdings_20260713_enriched.csv")
        holding_summary = load_text("derived_data/holdings_summary_by_account_asset_tenor.csv")
        region_summary = load_text("derived_data/local_gov_bond_region_summary.csv")
        valuations = load_text("derived_data/ifind_bond_valuation_top_holdings_20260714.csv")
        allocation_raw = load_text("derived_data/ifind_30bn_allocation_raw_20260716.csv")
        issuance = load_text(
            "全部数据/数据/03_供求面分析师_发行持仓需求/ifind_supply_demand_gov_local_bond_issuance_202607.json"
        )
        supply_calendar = load_text(
            "全部数据/数据/03_供求面分析师_发行持仓需求/ifind_supply_calendar_20260716_20260815.json"
        )
        supply_calendar_bond = load_text(
            "全部数据/数据/03_供求面分析师_发行持仓需求/ifind_treasury_local_policybank_supply_20260716_20260815.json"
        )
        supply_news_calendar = load_text(
            "全部数据/数据/03_供求面分析师_发行持仓需求/ifind_supply_news_calendar_20260716_20260815.json"
        )
        treasury_curve = load_text(
            "全部数据/数据/03_供求面分析师_发行持仓需求/ifind_treasury_yield_curve_20260716.json"
        )

        prompt = f"""你是债券供求面分析师，负责分析利率债供给、配置需求、持仓结构、地方债区域供给和二级市场流动性。

{context}

【持仓明细】
{holdings}

【持仓期限结构】
{holding_summary}

【地方债区域汇总】
{region_summary}

【重点持仓券估值】
{valuations}

【30亿配置相关原始数据】
{allocation_raw}

【iFinD 国债与地方债发行/净融资数据】
{issuance}

【iFinD 国债、地方债、政金债发行与缴款日历：未来 1-4 周供给压力】
{supply_calendar}

【iFinD 债券服务发行/缴款/净融资补数】
{supply_calendar_bond}

【iFinD 发行与缴款新闻补充】
{supply_news_calendar}

【iFinD 国债收益率曲线】
{treasury_curve}

请输出供求面分析报告，至少包括：
1. 当前持仓中的国债、地方债、期限和账户结构。
2. 地方债区域集中度与强弱区域配置需求。
3. 重点券估值、利差和剩余期限反映的供求状态。
4. 一级发行、二级流动性、配置盘再投资需求的判断。
5. 对未来 1-4 周国债、地方债、政金债供给压力进行分周评估。
6. 对增配、维持、压降或观察品种的建议。

结尾附一张 Markdown 表格：品种/期限/区域、供给状态、需求状态、利差补偿、建议动作、风险。另附一张未来 1-4 周供给压力表。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "supply_demand_report": report}

    return supply_demand_analyst_node
