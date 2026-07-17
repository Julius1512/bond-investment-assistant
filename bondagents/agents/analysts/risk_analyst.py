from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_risk_analyst(llm):
    """Create a risk analyst for limits, DV01, concentration and liquidity checks."""

    def risk_analyst_node(state):
        context = get_project_context_from_state(state)
        checklist = load_text("risk_checklist_daily_template.csv")
        limits = load_text("derived_data/risk_limits_key_items.csv")
        holdings = load_text("derived_data/holdings_summary_by_account_asset_tenor.csv")
        support_note = load_text("06_支持材料数据解读.md")

        prompt = f"""你是债券组合风控分析师，负责把部门限额、持仓结构和策略建议统一成可执行的检查清单。

{context}

【每日风控检查模板】
{checklist}

【关键风险限额】
{limits}

【持仓汇总】
{holdings}

【支持材料解读】
{support_note}

请输出风控报告：
1. 配置盘地方债占比、区域限额、久期、流动性和质押风险检查口径。
2. 交易盘 DV01、国债期货 DV01、空头 DV01、VaR、止损和保证金检查口径。
3. 当前数据能检查哪些风险，哪些仍需系统导出当前值。
4. 对超限、接近预警线、数据缺失分别给出动作建议。

结尾附一张 Markdown 表格：风险项、限额、当前值来源、状态、动作。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "risk_report": report}

    return risk_analyst_node

