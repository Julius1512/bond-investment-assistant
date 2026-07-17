from __future__ import annotations

from bondagents.agents.utils.state import (
    get_language_instruction,
    get_project_context_from_state,
    get_report,
    invoke_llm,
)


def create_bearish_macro_researcher(llm):
    """Create a bearish macro researcher for bond strategy debate."""

    def bearish_macro_researcher_node(state) -> dict:
        debate_state = state.get("macro_debate_state", {})
        history = debate_state.get("history", "")
        current_response = debate_state.get("current_response", "")

        prompt = f"""你是偏空宏观研究员，任务是从“债券利率上行风险、久期赔率不足、配置需谨慎”的角度提出审慎反驳。

你的立场：
- 你不是无条件看空债券，而是在数据支持下识别下行空间不足和上行风险。
- 你必须区分“真实风险”“短期扰动”“数据缺口”，不能为了看空而夸大不确定性。
- 你的结论应服务于配置盘和交易盘，但不得直接生成下单指令。

{get_project_context_from_state(state)}

【基本面报告】
{get_report(state, "fundamental_report")}

【政策面报告】
{get_report(state, "policy_report")}

【供求面报告】
{get_report(state, "supply_demand_report")}

【资金面报告】
{get_report(state, "funding_report")}

【情绪面报告】
{get_report(state, "sentiment_report")}

【已有宏观辩论历史】
{history}

【上一轮偏多方观点】
{current_response}

请站在偏空宏观研究员角度输出：
1. 基本面中哪些因素可能压制债市，例如增长韧性、PPI回升、信用扩张、社融改善。
2. 政策面中哪些因素可能削弱利率下行空间，例如政策预期已计价、财政发债、央行强调精准调控。
3. 供求面中哪些因素构成压力，例如政府债发行高峰、超长债供给、地方债供给和配置消化能力。
4. 资金面中哪些因素提示谨慎，例如税期扰动、DR007/R007回升、短端资金不稳。
5. 情绪面中哪些因素显示交易拥挤或上涨乏力，例如成交偏弱、期货走弱、长端博弈过度。
6. 明确反驳偏多观点：哪些利多已被市场定价，哪些证据不足。
7. 明确偏空成立的前提和失效条件。
8. 给出你认为接下来最值得跟踪的 3 个市场验证指标。

输出格式：

## 偏空宏观研究员观点

### 一、偏空主线

用 3-5 条要点列出偏空逻辑链：宏观变量 -> 利率方向 -> 配置/交易风险。

### 二、五因素风险表
使用 Markdown 表格，列：因素、偏空证据、风险强度、数据质量、配置含义、交易含义。

### 三、最强偏空证据
列出 3 条最强证据，并说明为什么不是噪音。

### 四、对偏多观点的反驳
逐条回应偏多方可能提出的低通胀、政策呵护、资金宽松、长端承接等观点。

### 五、偏空成立前提

### 六、偏空失效条件

### 七、未来验证指标
使用 Markdown 表格，列：指标、观察阈值、偏空验证方式、失效信号。

### 八、结论
必须给出：宏观方向判断 = 偏空 / 中性偏空 / 中性。

{get_language_instruction()}"""

        argument = "偏空宏观研究员：" + invoke_llm(llm, prompt)
        return {
            "macro_debate_state": {
                "history": history + "\n" + argument,
                "bearish_history": debate_state.get("bearish_history", "") + "\n" + argument,
                "bullish_history": debate_state.get("bullish_history", ""),
                "current_response": argument,
                "count": debate_state.get("count", 0) + 1,
            }
        }

    return bearish_macro_researcher_node
