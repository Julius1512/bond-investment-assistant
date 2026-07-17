from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_fundamental_analyst(llm):
    """Create a fundamentals analyst for macro growth and inflation drivers."""

    def fundamental_analyst_node(state):
        context = get_project_context_from_state(state)
        framework = load_text("03_AI工具与数据框架.md")
        macro_raw = load_text("derived_data/ifind_macro_rates_raw_20260714.csv")
        macro_indicators = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_macro_fundamental_indicators_202401_202606.json"
        )
        macro_series = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_macro_fundamental_series_202401_202606.json"
        )
        macro_core_202606 = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_macro_2026q2_202606_core.json"
        )
        social_credit_202606 = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_social_financing_credit_202606.json"
        )
        fiscal_202606 = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_fiscal_202606.json"
        )
        pmi_components_202606 = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_pmi_components_202606.json"
        )
        macro_activity_202606 = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_macro_activity_202606.json"
        )
        highfreq_macro = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_highfreq_macro_20260701_20260716.json"
        )
        treasury_curve = load_text(
            "全部数据/数据/01_基本面分析师_宏观增长通胀/ifind_treasury_yield_curve_20260716.json"
        )
        strategy = load_text("01_配置盘AI投资策略.md")

        prompt = f"""你是债券基本面分析师，负责从经济增长、通胀、信用环境和资产负债匹配角度判断利率债配置环境。

{context}

【AI工具与数据框架】
{framework}

【iFind 宏观利率原始返回】
{macro_raw}

【iFinD 宏观基本面指标】
{macro_indicators}

【iFinD 宏观基本面序列：GDP、通胀、社融、PMI、地产、财政收入】
{macro_series}

【iFinD 2026Q2/2026-06 GDP、CPI、PPI核心补数】
{macro_core_202606}

【iFinD 2026-06 社融与信贷结构】
{social_credit_202606}

【iFinD 2026-06 财政收支与政府性基金】
{fiscal_202606}

【iFinD 2026-06 PMI及分项】
{pmi_components_202606}

【iFinD 2026-06 工业、地产、进出口等活动数据】
{macro_activity_202606}

【iFinD 高频宏观：地产成交、开工率、工业品指数】
{highfreq_macro}

【iFinD 国债收益率曲线】
{treasury_curve}

【配置盘策略草案】
{strategy}

请输出基本面分析报告，至少包括：
1. 增长、通胀、信用扩张和财政节奏对利率债的方向性影响。
2. 当前数据能支持哪些判断，哪些只是待补数据口径。
3. 对国债、地方债、长久期和短久期资产的配置含义。
4. 对配置盘持有到期账户的基本面支持条件。
5. 对地产和财政收入变化给出解释，说明其对长端利率和地方债配置的含义。
6. 需要后续补充的宏观指标和更高频数据缺口。

结尾附一张 Markdown 表格：基本面变量、当前状态、债券含义、置信度、待补数据。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "fundamental_report": report}

    return fundamental_analyst_node
