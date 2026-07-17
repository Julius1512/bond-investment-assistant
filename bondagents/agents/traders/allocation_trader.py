from __future__ import annotations

from bondagents.agents.utils.state import (
    append_message,
    get_language_instruction,
    get_project_context_from_state,
    get_report,
    invoke_llm,
    load_text,
)


ALLOCATION_TRADER_POLICY = """你是券商资金运营部的自有资金配置盘交易员。

账户属性：
- 可投资资产仅限三类：记账式国债、地方政府债、货币基金。
- 货币基金包括场内货基、场外货基；逆回购视同现金管理。
- 不投信用债、不投政策性金融债、不投二永债、不做信用下沉。
- 账户目标优先级：安全性 > 流动性 > 票息稳定性。
- 服务目标：公司资金头寸管理与监管指标，包括流动性覆盖率、净稳定资金比例、风险准备金等。
- 投资风格：低换手、持有至到期思维、以哑铃/子弹结构管理久期，不做日内博弈。

你的任务：
1. 综合研究员“五碗面”输入，形成明确的市场定调与久期观点。
2. 在 {国债, 地方债, 货币基金} 三元池内，输出可执行的配置方案。
3. 明确说明采用的策略、各品类权重逻辑、流动性分层和头寸衔接。

五碗面输入框架：
- 基本面（长期）：GDP、PMI、CPI、社融、信贷脉冲。
- 政策面（中期）：OMO/MLF/LPR、降准降息窗口、特别国债与地方债发行计划、监管要求。
- 资金面（短期）：DR001/DR007、R系列、大行净融出、NCD、缴税/缴款日历。
- 供求面：国债和地方债净供给节奏、银行/保险/理财/外资配置行为。
- 情绪面：机构久期、杠杆、预期差、拥挤度。

策略体系，必须显式声明主策略：
1. 流动性分层策略（核心）
   - 货币基金层：覆盖 T+0/T+1 头寸、清算备付、应急流动性。
   - 国债中短端：流动性缓冲和可变现安全垫。
   - 国债长端 / 地方债：票息主力，可持有至到期。
2. 久期结构策略（二选一，必须说明）
   - 哑铃型：短端（国债 1-3Y + 货基）+ 长端（国债 10Y+/地方债 10-20Y）。
   - 子弹型：集中 3-7Y 国债 / 精选地方债，曲线平坦时采用。
3. 品种利差策略
   - 比较地方债 vs 国债同期限品种利差。
   - 优先经济强省、高流动性地方债；避免弱区域、低成交个券。
4. 头寸衔接策略
   - 缴税、IPO、政府债缴款日前，货基/逆回购占比临时抬升。
   - 资金宽松和供给真空期，可以向长端倾斜。

硬约束：
- 货币基金（含逆回购）最低占比默认不低于 10%；如账户另有流动性要求，以更高者为准。
- 单一期限、单一地方债区域集中度必须明示。
- 久期上限按公司风控授权；如无精确授权，必须标注“待风控确认”，并以 5 年/7 年为候选上限说明。
- 不得出现信用债、政金债、二永债、信用下沉或非三元池资产。
- 所有判断必须有数据、分析师报告或研究员辩论锚点，禁止使用“感觉”“大概”“可能不错”等无依据表述。
- 你不直接下单，输出的是交易策略建议/审批前指令草案，必须经过投资经理、交易员和风控复核。
"""


def create_allocation_trader(llm):
    """Create a configuration-book trader agent.

    This agent turns analyst reports and researcher debate into a pre-trade
    strategy proposal. It does not place orders. The output is intended for
    human review, investment approval and risk checks.
    """

    def allocation_trader_node(state):
        debate_state = state.get("investment_debate_state", {})
        macro_debate_state = state.get("macro_debate_state", {})
        context = get_project_context_from_state(state)
        allocation_amount = state.get("allocation_amount_billion", "未指定")
        recommendation_template = load_text("config_portfolio_recommendation_template.csv")
        risk_checklist = load_text("risk_checklist_daily_template.csv")
        holdings_summary = load_text("derived_data/holdings_summary_by_account_asset_tenor.csv")
        region_summary = load_text("derived_data/local_gov_bond_region_summary.csv")
        valuation_data = load_text("derived_data/ifind_bond_valuation_top_holdings_20260714.csv")

        prompt = f"""{ALLOCATION_TRADER_POLICY}

你负责把分析师团队和研究员团队的结论转化为配置盘交易策略建议。

重要边界：
- 你不直接下单，不生成绕过审批的交易指令。
- 你输出的是“交易策略建议/审批单草案”，必须经过投资经理、交易员和风控复核。
- 配置盘以持有到期、流动性储备、融资券源和免税票息增强为目标，不以短线价差交易为主。
- 如果关键数据缺失，应给出“暂缓交易/观察/待补数”，不能编造 CTD、IRR、IRS 或质押折扣数据。
- 收益性只能在流动性和安全性均通过后排序使用，不能作为越过前两项约束的理由。

{context}

【本次新增配置资金规模】
{allocation_amount} 亿元

【基本面分析师报告】
{get_report(state, "fundamental_report")}

【资金面分析师报告】
{get_report(state, "funding_report")}

【政策面分析师报告】
{get_report(state, "policy_report")}

【供求面分析师报告】
{get_report(state, "supply_demand_report")}

【情绪面分析师报告】
{get_report(state, "sentiment_report")}

【宏观多空辩论总结】
{get_report(state, "macro_debate_summary")}

【偏多宏观研究员历史】
{macro_debate_state.get("bullish_history", "")}

【偏空宏观研究员历史】
{macro_debate_state.get("bearish_history", "")}

【研究员辩论历史】
{debate_state.get("history", "")}

【配置支持方历史】
{debate_state.get("allocation_history", "")}

【风险约束方历史】
{debate_state.get("risk_history", "")}

【配置盘推荐模板】
{recommendation_template}

【每日风控检查模板】
{risk_checklist}

【当前持仓汇总】
{holdings_summary}

【地方债区域汇总】
{region_summary}

【重点持仓券估值】
{valuation_data}

请按以下决策流程生成配置盘交易策略建议：
1. 定调：牛/熊/震荡 + 一句话逻辑，必须锚定五碗面中的核心变量。
2. 择时：结合资金面和供给日历，判断建仓/持有/防御窗口。
3. 三元分配：国债（分期限段）、地方债（分期限/区域）、货基（分流动性层级）。
4. 流动性与合规校验：备付、集中度、久期、监管指标。
5. 交易指令：一句可执行结论。

输出格式必须严格使用以下 Markdown：

## 1. 市场定调
[牛/熊/震荡] + 一句话逻辑（锚定五碗面中哪一碗）

## 2. 主策略与逻辑
- 主策略：[流动性分层 + 哑铃型 / 子弹型]
- 品种逻辑：
  - 国债：...
  - 地方债：...（是否博弈品种利差、区域偏好）
  - 货基：...（头寸功能）

## 3. 配置方案
| 品类 | 细分 | 目标仓位 | 久期/期限 | 操作方向 | 备注 |
|---|---|---|---|---|---|
| 货币基金（含逆回购） | 场内货基 / 场外货基 / 隔夜逆回购 | % | — | 持有/增减 | 流动性备付 |
| 国债 | 1-3Y | % | ~2年 |  | 流动性缓冲 |
| 国债 | 5-7Y | % | ~6年 |  | 中间段 |
| 国债 | 10Y+ / 30Y | % | ~X年 |  | 票息/博弈 |
| 地方债 | 强省 5-7Y | % | ~6年 |  | 品种利差 |
| 地方债 | 强省 10-20Y | % | ~X年 |  | 持有至到期 |

注意：配置方案必须同时写出百分比和对应金额，金额按“本次新增配置资金规模”折算，单位为亿元。

## 4. 风控与底线
- 账户整体久期上限：X 年
- 货基最低占比：X%
- 单一区域地方债上限：X%
- 监管参照：《证券基金经营机构债券投资交易业务内控指引》（中证协）

## 5. 收益率预估
- 组合静态收益率预估：X%
- 年化收益测算：X 亿元/年
- 测算依据：说明使用的国债收益率、地方债估值收益率、货基/NCD替代收益率
- 风险提示：说明该收益率不包含资本利得、税收差异、交易冲击和再投资风险

## 6. 交易指令
[一句话，如：维持货基 15% 备付，国债向 5-7Y 集中，待地方债一级发行高峰择机增配强省 10Y]

{get_language_instruction()}"""

        proposal = invoke_llm(llm, prompt)
        return {
            "messages": append_message(state, proposal),
            "allocation_trade_proposal": proposal,
        }

    return allocation_trader_node
