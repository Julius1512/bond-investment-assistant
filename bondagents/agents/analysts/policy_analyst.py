from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    invoke_llm,
    load_text,
)


def create_policy_analyst(llm):
    """Create a policy analyst for monetary, fiscal and regulatory signals."""

    def policy_analyst_node(state):
        context = get_project_context_from_state(state)
        framework = load_text("03_AI工具与数据框架.md")
        support_note = load_text("06_支持材料数据解读.md")
        risk_limits = load_text("derived_data/risk_limits_key_items.csv")
        policy_news = load_text(
            "全部数据/数据/02_政策面分析师_货币财政监管/ifind_policy_bond_news_20260701_20260716.json"
        )
        policy_window = load_text(
            "全部数据/数据/02_政策面分析师_货币财政监管/ifind_policy_window_20260701_20260716.json"
        )
        omo_maturity = load_text(
            "全部数据/数据/02_政策面分析师_货币财政监管/ifind_repo_maturity_omo_20260701_20260815.json"
        )
        omo_mlf_precise = load_text(
            "全部数据/数据/02_政策面分析师_货币财政监管/ifind_omo_mlf_maturity_20260716_20260815.json"
        )

        prompt = f"""你是债券政策面分析师，负责分析货币政策、财政政策、监管要求和部门风控约束对债券投资的影响。

{context}

【AI工具与数据框架】
{framework}

【支持材料解读】
{support_note}

【关键风险限额】
{risk_limits}

【iFinD 政策与债市新闻】
{policy_news}

【iFinD 政策窗口：央行公开市场、MLF/LPR、财政发债、地方债、监管窗口指导】
{policy_window}

【iFinD 公开市场操作与到期】
{omo_maturity}

【iFinD 公开市场与 MLF 到期精确补数】
{omo_mlf_precise}

请输出政策面分析报告，至少包括：
1. 货币政策取向对资金利率、收益率曲线和久期的影响。
2. 财政政策和地方债供给对地方债配置的影响。
3. 监管、会计分类和 HTM 稳定性对配置盘操作的约束。
4. 部门风控限额如何影响配置盘和交易盘策略。
5. 央行公开市场、MLF/LPR、财政发债节奏、地方债发行和监管窗口指导对未来 1-4 周债市的影响。
6. 哪些政策信息需要人工从会议、公告或部门终端补充。

结尾附一张 Markdown 表格：政策变量、当前解读、投资影响、约束条件、复核事项。
{get_language_instruction()}"""

        report = invoke_llm(llm, prompt)
        return {"messages": append_message(state, report), "policy_report": report}

    return policy_analyst_node
