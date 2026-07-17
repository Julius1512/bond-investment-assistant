# BondAgents 子模块说明

本目录参考 `TradingAgents` 的 analysts / researchers / traders 结构，为“华泰债券投资交易助手”定制债券投资 Agent 模块。

## 一、模块结构

```text
bondagents/
  agents/
    analysts/
      fundamental_analyst.py     # 基本面：增长、通胀、信用、财政节奏
      policy_analyst.py          # 政策面：货币政策、财政政策、监管和会计约束
      supply_demand_analyst.py   # 供求面：发行、配置需求、持仓结构、区域供给
      funding_analyst.py         # 资金面：DR007/R007/FR007、回购融资、短端流动性
      sentiment_analyst.py       # 情绪面：风险偏好、期货表现、利差和弱信号
    researchers/
      bullish_macro_researcher.py  # 偏多宏观研究员
      bearish_macro_researcher.py  # 偏空宏观研究员
      macro_debate_moderator.py    # 宏观辩论主持人与市场洞察总结
      allocation_researcher.py   # 配置支持方研究员
      risk_researcher.py         # 风险约束方研究员
    traders/
      allocation_trader.py       # 配置盘交易 Agent，输出审批前策略建议
    utils/
      state.py                   # 共享状态、文件读取和 LLM 调用工具
```

## 二、分析师体系

| 分析师 | 输出字段 | 研究重点 |
|---|---|---|
| `create_fundamental_analyst` | `fundamental_report` | 经济增长、通胀、信用环境、财政节奏对利率债方向的影响 |
| `create_policy_analyst` | `policy_report` | 货币政策、财政政策、监管要求、HTM 会计分类和风控约束 |
| `create_supply_demand_analyst` | `supply_demand_report` | 利率债供给、配置需求、持仓期限结构、地方债区域集中度 |
| `create_funding_analyst` | `funding_report` | DR007、R007、FR007、回购融资、短端流动性储备 |
| `create_sentiment_analyst` | `sentiment_report` | 市场风险偏好、国债期货表现、利差变化、弱信号和待补数 |

## 三、State 输入约定

最小 state：

```python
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
}
```

每个 analyst 读取项目内已有 Markdown / CSV 数据文件，并向 state 写入一个报告字段。

## 四、建议执行顺序

```text
fundamental_analyst
-> policy_analyst
-> supply_demand_analyst
-> funding_analyst
-> sentiment_analyst
-> bullish_macro_researcher
-> bearish_macro_researcher
-> bullish_macro_researcher
-> macro_debate_moderator
-> allocation_researcher
-> risk_researcher
-> allocation_trader
```

分析师先从基本面、政策面、供求面、资金面、情绪面形成五因素报告；宏观研究员先围绕“偏多 vs 偏空”做方向辩论；配置研究员再围绕“配置支持 vs 风险约束”辩论；最后由配置盘交易 Agent 按“流动性 > 安全性 > 收益性”生成审批前策略建议。

## 五、宏观研究员提示词框架

| 研究员 | 输出状态 | 研究重点 |
|---|---|---|
| `create_bullish_macro_researcher` | `macro_debate_state.bullish_history` | 从增长偏弱、低通胀、政策呵护、资金平稳、长端承接等角度寻找债券偏多证据，并回应偏空观点 |
| `create_bearish_macro_researcher` | `macro_debate_state.bearish_history` | 从增长韧性、PPI 回升、供给压力、税期扰动、交易拥挤等角度识别债券偏空风险，并回应偏多观点 |
| `create_macro_debate_moderator` | `macro_debate_summary` | 汇总多空辩论，输出核心分歧、共同事实、预期差、情景推演和市场洞察 |

推荐宏观辩论结构：

```text
偏多宏观研究员：开篇立论
-> 偏空宏观研究员：反驳与风险识别
-> 偏多宏观研究员：再回应与修正
-> 宏观辩论主持人：结构化总结和市场洞察
```

## 六、注意事项

- 当前实现不强绑定 LangGraph 或 LangChain，只要求 `llm` 支持 `invoke(prompt)` 或本身可调用。
- Agent 会读取项目内已有数据文件，因此运行时应从项目根目录执行。
- 情绪面和衍生品相关数据当前仍有缺口，CTD、IRR、基差、IRS 曲线不足时只能标记为弱信号或待补数。
- 配置盘交易 Agent 不直接下单，只输出需要人工审批和风控复核的策略建议。
- 后续生产化应将限额、集中度、DV01、VaR、HTM 重分类风险等硬约束前置为规则计算，再交给 LLM 解释。
