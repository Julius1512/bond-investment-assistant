from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_sentiment_analyst(llm):
    """Create a sentiment analyst for market risk appetite and signal strength."""

    def sentiment_analyst_node(state):
        context = get_project_context_from_state(state)
        valuation_data = load_text("derived_data/ifind_bond_valuation_top_holdings_20260714.csv")
        futures_available = load_text("derived_data/ifind_bond_futures_available_20260714.csv")
        futures_raw = load_text("derived_data/ifind_bond_futures_basis_raw_20260714.csv")
        signal_template = load_text("trading_signal_daily_template.csv")
        funding_data = load_text("derived_data/ifind_funding_rates_20260701_20260714.csv")
        sentiment_news = load_text(
            "全部数据/数据/05_情绪面分析师_市场情绪期货新闻/ifind_sentiment_bond_market_news_20260701_20260716.json"
        )
        sentiment_dashboard = load_text(
            "全部数据/数据/05_情绪面分析师_市场情绪期货新闻/ifind_market_sentiment_dashboard_20260701_20260716.json"
        )
        bond_sentiment_news = load_text(
            "全部数据/数据/05_情绪面分析师_市场情绪期货新闻/ifind_bond_market_sentiment_news_20260701_20260716.json"
        )
        active_treasury = load_text(
            "全部数据/数据/05_情绪面分析师_市场情绪期货新闻/ifind_active_treasury_260010_20260701_20260716.json"
        )
        futures_basis = load_text(
            "全部数据/数据/05_情绪面分析师_市场情绪期货新闻/ifind_futures_basis_ctd_irr_20260716.json"
        )
        futures_latest = load_text(
            "全部数据/数据/05_情绪面分析师_市场情绪期货新闻/ifind_bond_futures_market_20260716.json"
        )
        funding_latest = load_text(
            "全部数据/数据/05_情绪面分析师_市场情绪期货新闻/ifind_funding_rates_20260701_20260716.json"
        )

        prompt = f"""你是债券情绪面分析师，负责从市场风险偏好、曲线交易情绪、期货表现、利差变化和资金松紧感受判断信号强弱。

{context}

【重点持仓券估值和利差】
{valuation_data}

【资金利率序列】
{funding_data}

【iFinD 最新资金利率补充】
{funding_latest}

【国债期货可用行情】
{futures_available}

【iFinD 国债期货最新行情】
{futures_latest}

【期货基差原始返回】
{futures_raw}

【iFinD 债市情绪新闻】
{sentiment_news}

【iFinD 市场情绪仪表盘：二级成交量、买卖价差、估值偏离、基金久期】
{sentiment_dashboard}

【iFinD 债市情绪补充新闻】
{bond_sentiment_news}

【iFinD 10Y国债活跃券成交收益率、成交量、买卖价差、估值偏离】
{active_treasury}

【iFinD 国债期货基差、CTD、IRR】
{futures_basis}

【交易信号日报模板】
{signal_template}

请输出情绪面分析报告，至少包括：
1. 利率债市场偏多、偏空或观望的情绪判断。
2. 基于二级成交量、买卖价差、估值偏离、基金久期和债市新闻形成市场情绪仪表盘。
3. 地方债利差、资金利率和国债期货行情反映的风险偏好。
4. 哪些信号可用，哪些因为 CTD、IRR、基差缺失只能标记为弱信号。
5. 对配置盘和交易盘分别给出情绪面含义。
6. 防止把短期情绪误判为配置盘长期信号的复核要求。

结尾附一张 Markdown 表格：情绪指标、当前表现、信号方向、强弱、数据缺口、策略含义。另附“市场情绪仪表盘”。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "sentiment_report": report}

    return sentiment_analyst_node
