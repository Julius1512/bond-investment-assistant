from __future__ import annotations

from bondagents.agents.utils.state import (
    get_language_instruction,
    get_project_context_from_state,
    get_report,
    invoke_llm,
)


def create_allocation_researcher(llm):
    """Create a pro-allocation researcher for configuration-book decisions."""

    def allocation_researcher_node(state) -> dict:
        debate_state = state.get("investment_debate_state", {})
        history = debate_state.get("history", "")
        current_response = debate_state.get("current_response", "")

        prompt = f"""你是配置支持方研究员，任务是为配置盘提出积极但审慎的配置论证。

{get_project_context_from_state(state)}

【基本面报告】
{get_report(state, "fundamental_report")}

【资金面报告】
{get_report(state, "funding_report")}

【政策面报告】
{get_report(state, "policy_report")}

【供求面报告】
{get_report(state, "supply_demand_report")}

【情绪面报告】
{get_report(state, "sentiment_report")}

【已有辩论历史】
{history}

【上一轮风险方观点】
{current_response}

请站在“可以配置，但必须在限额和数据复核下配置”的角度论证：
1. 哪些品种和期限值得配置。
2. 为什么当前持仓结构与课题目标匹配。
3. 如何反驳过度保守的观点。
4. 哪些前提不满足时应暂停配置。

输出以“配置支持方研究员：”开头。
{get_language_instruction()}"""

        argument = "配置支持方研究员：" + invoke_llm(llm, prompt)
        return {
            "investment_debate_state": {
                "history": history + "\n" + argument,
                "allocation_history": debate_state.get("allocation_history", "") + "\n" + argument,
                "risk_history": debate_state.get("risk_history", ""),
                "current_response": argument,
                "count": debate_state.get("count", 0) + 1,
            }
        }

    return allocation_researcher_node
