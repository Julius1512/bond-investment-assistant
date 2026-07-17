from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_funding_analyst(llm):
    """Create a funding analyst for repo and money-market conditions."""

    def funding_analyst_node(state):
        context = get_project_context_from_state(state)
        funding_data = load_text("derived_data/ifind_funding_rates_20260701_20260714.csv")
        funding_data_latest = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_funding_rates_20260701_20260716.json"
        )
        funding_cost_curve = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_funding_cost_curve_20260701_20260716.json"
        )
        repo_maturity = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_repo_maturity_omo_20260701_20260815.json"
        )
        repo_dr_r_gc = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_repo_dr_r_gc_20260701_20260716.json"
        )
        ncd_curve = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_ncd_aaa_curve_20260701_20260716.json"
        )
        omo_mlf_precise = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_omo_mlf_maturity_20260716_20260815.json"
        )
        irs_curve = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_irs_fr007_curve_20260716.json"
        )
        money_fund = load_text(
            "全部数据/数据/04_资金面分析师_资金利率流动性/ifind_money_fund_performance_20260716.json"
        )
        raw_macro = load_text("derived_data/ifind_macro_rates_raw_20260714.csv")

        prompt = f"""你是资金面分析师，负责评估 DR007、R007、FR007、资金利率趋势对债券配置和交易的影响。

{context}

【资金利率序列】
{funding_data}

【iFinD 最新资金利率补充】
{funding_data_latest}

【iFinD 资金成本曲线：DR007、R007、GC001、GC007、同业存单收益率】
{funding_cost_curve}

【iFinD DR/R/GC 精确补数】
{repo_dr_r_gc}

【iFinD 同业存单 AAA 曲线】
{ncd_curve}

【iFinD 回购到期与公开市场操作】
{repo_maturity}

【iFinD OMO/MLF到期精确补数】
{omo_mlf_precise}

【iFinD FR007 IRS 曲线】
{irs_curve}

【iFinD 货币基金收益率与规模】
{money_fund}

【iFind 原始返回】
{raw_macro}

请输出资金面分析报告：
1. 判断 2026-07-01 至 2026-07-14 的资金利率变化。
2. 形成资金成本曲线，覆盖 DR007、R007、GC001、GC007、同业存单收益率和回购/公开市场到期。
3. 解释资金成本曲线对现券久期、IRS、回购融资和流动性储备的影响。
4. 给出配置盘是否应提高货基/逆回购/短端国债储备的建议。
5. 给出交易盘是否可将资金面作为做多久期或收固定 IRS 的支持条件。
6. 明确哪些结论需要更长历史分位验证。

结尾附一张 Markdown 表格：指标、最新值、趋势、资金成本曲线含义、策略含义、复核事项。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "funding_report": report}

    return funding_analyst_node
