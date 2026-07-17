from __future__ import annotations

from bondagents.agents.utils.state import (
    get_language_instruction,
    get_project_context_from_state,
    get_report,
    invoke_llm,
)


def create_macro_debate_moderator(llm):
    """Create a moderator that turns bullish/bearish debate into market insight."""

    def macro_debate_moderator_node(state) -> dict:
        debate_state = state.get("macro_debate_state", {})
        history = debate_state.get("history", "")
        bullish_history = debate_state.get("bullish_history", "")
        bearish_history = debate_state.get("bearish_history", "")

        prompt = f"""你是宏观辩论主持人与市场洞察总结员，任务是把偏多宏观研究员和偏空宏观研究员的辩论转化为结构化市场洞察。

你的职责：
- 不站队，不简单平均多空观点。
- 找出真正影响债券市场定价的核心分歧。
- 区分“已被市场定价的观点”“仍有预期差的观点”“数据不足不能判断的观点”。
- 输出可用于后续配置盘和交易盘判断的深度洞察，但不得直接下单。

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

【偏多宏观研究员观点】
{bullish_history}

【偏空宏观研究员观点】
{bearish_history}

【完整宏观辩论历史】
{history}

请输出结构化宏观辩论纪要和市场洞察：

## 宏观多空辩论总结

### 一、辩论结论摘要
用 3-5 条要点总结当前债券市场宏观方向，必须说明是偏多、偏空还是震荡。

### 二、多空核心分歧表
使用 Markdown 表格，列：分歧主题、偏多观点、偏空观点、当前证据、谁更占优、需要验证的数据。

### 三、共同认可的事实
列出双方都不能否认的事实，例如资金面状态、政策约束、供给缺口、情绪状态。

### 四、真正的预期差
指出市场可能没有充分定价的 3 个变量，并说明为什么重要。

### 五、情景推演
使用 Markdown 表格，列：情景、触发条件、利率方向、配置盘含义、交易盘含义、风险控制。
至少包含：
1. 偏多情景
2. 中性震荡情景
3. 偏空情景

### 六、市场洞察
输出 5 条高质量洞察，每条都要包含“观察变量 -> 市场含义 -> 行动倾向/风险提示”。

### 七、后续跟踪清单
使用 Markdown 表格，列：指标、为什么重要、偏多阈值、偏空阈值、数据来源。

### 八、最终宏观方向判断
必须给出：
- 宏观方向：偏多 / 中性偏多 / 中性震荡 / 中性偏空 / 偏空
- 置信度：高 / 中 / 低
- 最大风险：一句话
- 最大机会：一句话

{get_language_instruction()}"""

        summary = invoke_llm(llm, prompt)
        return {
            "macro_debate_state": {
                **debate_state,
                "summary": summary,
                "history": history + "\n宏观辩论主持人：" + summary,
                "current_response": summary,
                "count": debate_state.get("count", 0) + 1,
            },
            "macro_debate_summary": summary,
        }

    return macro_debate_moderator_node
