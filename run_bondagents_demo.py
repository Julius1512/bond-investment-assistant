from bondagents.agents.analysts import (
    create_fundamental_analyst,
    create_funding_analyst,
    create_policy_analyst,
    create_sentiment_analyst,
    create_supply_demand_analyst,
)
from bondagents.agents.researchers import (
    create_allocation_researcher,
    create_bearish_macro_researcher,
    create_bullish_macro_researcher,
    create_macro_debate_moderator,
    create_risk_researcher,
)
from bondagents.agents.traders import create_allocation_trader


class EchoLLM:
    """Minimal demo LLM.

    Replace this with a real LLM object exposing invoke(prompt) when running
    actual analysis.
    """

    def invoke(self, prompt):
        class Response:
            content = "示例输出：真实运行时这里会生成专题报告。提示词长度=" + str(len(prompt))

        return Response()


def main():
    llm = EchoLLM()
    state = {
        "topic": "AI债券投资策略",
        "trade_date": "2026-07-14",
        "account": "配置盘/交易盘",
        "objective": "形成可复核的配置盘和交易盘债券投资策略",
        "messages": [],
        "investment_debate_state": {
            "history": "",
            "allocation_history": "",
            "risk_history": "",
            "current_response": "",
            "count": 0,
        },
        "macro_debate_state": {
            "history": "",
            "bullish_history": "",
            "bearish_history": "",
            "current_response": "",
            "count": 0,
        },
    }

    for factory in [
        create_fundamental_analyst,
        create_policy_analyst,
        create_supply_demand_analyst,
        create_funding_analyst,
        create_sentiment_analyst,
    ]:
        state.update(factory(llm)(state))

    state.update(create_bullish_macro_researcher(llm)(state))
    state.update(create_bearish_macro_researcher(llm)(state))
    state.update(create_bullish_macro_researcher(llm)(state))
    state.update(create_macro_debate_moderator(llm)(state))
    state.update(create_allocation_researcher(llm)(state))
    state.update(create_risk_researcher(llm)(state))
    state.update(create_allocation_trader(llm)(state))

    print("Generated fields:")
    for key in [
        "fundamental_report",
        "policy_report",
        "supply_demand_report",
        "funding_report",
        "sentiment_report",
        "macro_debate_state",
        "macro_debate_summary",
        "investment_debate_state",
        "allocation_trade_proposal",
    ]:
        print("-", key, "=>", type(state.get(key)).__name__)


if __name__ == "__main__":
    main()
