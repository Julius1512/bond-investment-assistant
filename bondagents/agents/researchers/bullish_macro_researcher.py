from __future__ import annotations

from bondagents.agents.utils.state import (
    get_language_instruction,
    get_project_context_from_state,
    get_report,
    invoke_llm,
)


def create_bullish_macro_researcher(llm):
    """Create a bullish macro researcher for bond strategy debate."""

    def bullish_macro_researcher_node(state) -> dict:
        debate_state = state.get("macro_debate_state", {})
        history = debate_state.get("history", "")
        current_response = debate_state.get("current_response", "")

        prompt = f"""你是偏多宏观研究员，任务是从“债券利率下行、久期和配置价值提升”的角度提出审慎但积极的论证。

你的立场：
- 你不是无条件看多债券，而是在数据支持下寻找偏多理由。
- 你必须区分“强信号”“弱信号”“待补数”，不能把数据缺口当成利多。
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

【上一轮偏空方观点】
{current_response}

请站在偏多宏观研究员角度输出：
1. 基本面中哪些因素支持利率债，例如增长修复斜率、通胀、信用扩张、社融结构。
2. 政策面中哪些因素支持债市，例如货币政策取向、财政货币协同、流动性呵护。
3. 供求面中哪些因素支持配置，例如配置需求、强区域地方债需求、供给节奏是否可被资金面吸收。
4. 资金面中哪些因素支持久期或底仓配置，例如 DR007/R007/FR007 走势、融资成本、流动性缓冲。
5. 情绪面中哪些因素显示债市仍有承接，例如长端/超长端表现、机构行为、市场风险偏好。
6. 明确反驳偏空观点：哪些风险被夸大，哪些只是短期扰动。
7. 明确偏多成立的前提和失效条件。
8. 给出你认为接下来最值得跟踪的 3 个市场验证指标。

输出格式：

## 偏多宏观研究员观点

### 一、偏多主线

用 3-5 条要点列出偏多逻辑链：宏观变量 -> 利率方向 -> 配置/交易含义。

### 二、五因素证据表
使用 Markdown 表格，列：因素、偏多证据、信号强度、数据质量、配置含义、交易含义。

### 三、最强偏多证据
列出 3 条最强证据，并说明为什么不是噪音。

### 四、对偏空观点的反驳
逐条回应偏空方可能提出的增长韧性、供给压力、资金扰动、交易拥挤等观点。

### 五、偏多成立前提

### 六、偏多失效条件

### 七、未来验证指标
使用 Markdown 表格，列：指标、观察阈值、偏多验证方式、失效信号。

### 八、结论
必须给出：宏观方向判断 = 偏多 / 中性偏多 / 中性。

{get_language_instruction()}"""

        argument = "偏多宏观研究员：" + invoke_llm(llm, prompt)
        return {
            "macro_debate_state": {
                "history": history + "\n" + argument,
                "bullish_history": debate_state.get("bullish_history", "") + "\n" + argument,
                "bearish_history": debate_state.get("bearish_history", ""),
                "current_response": argument,
                "count": debate_state.get("count", 0) + 1,
            }
        }

    return bullish_macro_researcher_node
