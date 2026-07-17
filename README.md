# AI债券投资策略实习汇报项目

本项目用于完成“AI债券投资策略”实习汇报，覆盖流动性储备投资运作中的两类账户：

- 配置盘：承担配置底仓、融资券源功能，品种以国债、地方债为主，仅考虑持有到期。
- 交易盘：通过债券交易获取超额收益，可做波段、套利，品种包括国债、地方债、国债期货、利率互换、债券借贷。

交付节奏：

- 配置盘策略：2026-07-24 前完成。
- 交易盘策略：2026-08-19 前完成。

文件说明：

- [00_项目进度统筹.md](00_项目进度统筹.md)：整体排期、任务拆解、检查点。
- [01_配置盘AI投资策略.md](01_配置盘AI投资策略.md)：持有到期、免税收益率、久期分层、券源功能策略。
- [02_交易盘AI投资策略.md](02_交易盘AI投资策略.md)：波段、曲线、期货、IRS、债券借贷与组合风控。
- [03_AI工具与数据框架.md](03_AI工具与数据框架.md)：数据、模型、提示词、信号和风控自动化框架。
- [04_汇报PPT提纲.md](04_汇报PPT提纲.md)：可直接转化为汇报材料的页结构。
- [06_支持材料数据解读.md](06_支持材料数据解读.md)：对持仓和风险限额支持材料的抽取、汇总和策略含义说明。
- [07_iFind市场数据补充说明.md](07_iFind市场数据补充说明.md)：iFind 补充市场数据的结果、可用字段和缺口说明。
- [08_配置盘交易Agent设计.md](08_配置盘交易Agent设计.md)：配置盘交易 Agent 的输入、输出、决策逻辑和代码位置。
- [data_update_template.csv](data_update_template.csv)：策略更新所需核心市场数据模板。
- [config_portfolio_recommendation_template.csv](config_portfolio_recommendation_template.csv)：配置盘推荐权重、评分和人工复核模板。
- [trading_signal_daily_template.csv](trading_signal_daily_template.csv)：交易盘每日信号、仓位预算和止损模板。
- [risk_checklist_daily_template.csv](risk_checklist_daily_template.csv)：配置盘和交易盘每日风控检查模板。
- [trade_review_template.md](trade_review_template.md)：单笔交易复盘模板。
- [backtest_case_template.md](backtest_case_template.md)：历史回测案例模板。
- [bondagents/README.md](bondagents/README.md)：参考 TradingAgents 构建的债券版 analysts / researchers 子模块说明。
- [run_bondagents_demo.py](run_bondagents_demo.py)：BondAgents 最小运行示例。

派生数据：

- [derived_data/holdings_20260713_enriched.csv](derived_data/holdings_20260713_enriched.csv)：2026-07-13 持仓明细清洗结果。
- [derived_data/holdings_summary_by_account_asset_tenor.csv](derived_data/holdings_summary_by_account_asset_tenor.csv)：持仓按账户、品种和期限汇总。
- [derived_data/local_gov_bond_region_summary.csv](derived_data/local_gov_bond_region_summary.csv)：地方债按区域档位汇总。
- [derived_data/risk_limits_extracted.csv](derived_data/risk_limits_extracted.csv)：风险限额表完整抽取。
- [derived_data/risk_limits_key_items.csv](derived_data/risk_limits_key_items.csv)：本项目相关关键限额抽取。
- [derived_data/ifind_bond_valuation_top_holdings_20260714.csv](derived_data/ifind_bond_valuation_top_holdings_20260714.csv)：重点持仓券中债估值和利差。
- [derived_data/ifind_funding_rates_20260701_20260714.csv](derived_data/ifind_funding_rates_20260701_20260714.csv)：DR007、R007、FR007资金利率。
- [derived_data/ifind_bond_futures_available_20260714.csv](derived_data/ifind_bond_futures_available_20260714.csv)：iFind可返回的国债期货相关行情。

当前已补充的可复用交付物口径：

- 配置盘：免税收益率测算、应税等价收益率、地方债评分、推荐权重和风控限额。
- 交易盘：方向、曲线、基差、IRS、借贷五类信号阈值，以及回测案例框架。
- 风控：久期、集中度、现金流缺口、DV01、回撤、止损、保证金和借贷还券风险。
- AI流程：数据更新、指标计算、信号生成、风控检查、人工复核、报告输出和交易后复盘。

当前市场锚点采用公开中债收益率曲线数据：财政部-中国国债收益率曲线显示 2026-07-14 的 1Y、3Y、5Y、7Y、10Y、30Y 国债收益率分别约为 1.12%、1.29%、1.45%、1.57%、1.74%、2.26%。实际汇报前应以部门终端或中债估值重新刷新。

建议下一步数据填充顺序：

1. 补齐国债和地方债曲线、地方债相对国债利差、免税应税等价收益率。
2. 补齐流动性、质押折扣、区域财政评分，形成配置盘推荐权重。
3. 补齐DR007、R007、FR007、同业存单利率，计算资金面分位。
4. 补齐国债期货CTD、IRR、基差和IRS曲线，形成交易盘信号日报。
5. 选择历史窗口完成2-3个回测案例，再同步到PPT图表。
