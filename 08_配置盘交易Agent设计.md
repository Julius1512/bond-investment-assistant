# 配置盘交易 Agent 设计

## 一、定位

配置盘交易 Agent 位于分析师团队和研究员团队之后，负责把前序报告转化为可复核的配置盘交易策略建议。

它不是自动下单模块，不绕过投资审批、交易员确认和风控复核。输出物是“交易策略建议/审批单草案”。

## 二、输入来源

| 来源 | 字段 | 作用 |
|---|---|---|
| 曲线分析师 | `market_curve_report` | 判断国债曲线、地方债利差、期限性价比 |
| 资金面分析师 | `funding_report` | 判断资金利率对久期、流动性和融资成本的影响 |
| 配置盘分析师 | `allocation_report` | 判断当前持仓结构、免税收益和推荐权重 |
| 衍生品分析师 | `derivatives_report` | 标记 IRS、CTD、IRR、基差等数据是否可用 |
| 风控分析师 | `risk_report` | 约束地方债占比、区域上限、DV01、VaR、现金流和质押风险 |
| 配置支持方研究员 | `investment_debate_state.allocation_history` | 提供配置理由和收益增强论证 |
| 风险约束方研究员 | `investment_debate_state.risk_history` | 提供反方约束、数据缺口和暂缓条件 |

## 三、输出字段

配置盘交易 Agent 输出：

```python
allocation_trade_proposal
```

该字段包含：

1. 总建议：增配、维持、压降、观察或暂缓。
2. 交易动作表：品种、期限/区域、动作、权重变化、理由、前置条件、风控检查。
3. 候选券筛选规则。
4. 暂缓/禁止交易条件。
5. 审批前检查清单。
6. 需要写入模板的字段。

## 四、决策逻辑

```text
分析师报告
  -> 形成事实和指标判断
研究员辩论
  -> 提炼支持配置的理由和风险约束
交易 Agent
  -> 生成交易策略建议
  -> 映射到风控检查表
  -> 输出人工复核清单
```

交易 Agent 的核心规则：

- 数据不足时输出“观察/暂缓”，不能编造交易信号。
- 配置盘以持有到期为主，不做短线价差交易。
- 地方债必须同时满足收益补偿、区域限额、流动性和质押条件。
- 国债用于流动性储备、融资券源和底仓稳定。
- 任何交易建议必须能追溯到数据、报告、限额和人工复核项。

## 五、执行顺序

建议执行链路：

```text
[market_curve_analyst, funding_analyst, derivatives_analyst]
-> [allocation_analyst, risk_analyst]
-> [allocation_researcher, risk_researcher]
-> allocation_trader
```

配置盘交易 Agent 必须最后执行，因为它依赖前序所有报告和辩论结果。

## 六、代码位置

```text
bondagents/agents/traders/allocation_trader.py
```

最小示例见：

```text
run_bondagents_demo.py
```

