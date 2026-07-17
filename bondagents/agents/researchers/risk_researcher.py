from __future__ import annotations

from bondagents.agents.utils.state import (
    get_language_instruction,
    get_project_context_from_state,
    get_report,
    invoke_llm,
)


def create_risk_researcher(llm):
    """Create a risk-side researcher for challenging allocation/trading ideas."""

    def risk_researcher_node(state) -> dict:
        debate_state = state.get("investment_debate_state", {})
        history = debate_state.get("history", "")
        current_response = debate_state.get("current_response", "")

        prompt = f"""你是风险约束方研究员，任务是审慎挑战配置盘和交易盘建议，防止把数据缺口误当成交易信号。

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

【上一轮配置支持方观点】
{current_response}

请站在“先核数据、守限额、再交易”的角度论证：
1. 哪些配置或交易建议证据不足。
2. 哪些限额、DV01、区域集中度、IRS/基差数据缺口可能导致误判。
3. 如何反驳过度乐观的收益增强观点。
4. 给出可以继续推进的条件清单。

输出以“风险约束方研究员：”开头。
{get_language_instruction()}"""

        argument = "风险约束方研究员：" + invoke_llm(llm, prompt)
        return {
            "investment_debate_state": {
                "history": history + "\n" + argument,
                "risk_history": debate_state.get("risk_history", "") + "\n" + argument,
                "allocation_history": debate_state.get("allocation_history", ""),
                "current_response": argument,
                "count": debate_state.get("count", 0) + 1,
            }
        }

    return risk_researcher_node
