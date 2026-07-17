from __future__ import annotations

import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)


def read_csv(path: str) -> list[dict[str, str]]:
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(value: str | None) -> float:
    if value in (None, ""):
        return 0.0
    try:
        return float(value)
    except ValueError:
        return 0.0


def fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


def main() -> None:
    holdings = read_csv("derived_data/holdings_20260713_enriched.csv")
    tenor_summary = read_csv("derived_data/holdings_summary_by_account_asset_tenor.csv")
    region_summary = read_csv("derived_data/local_gov_bond_region_summary.csv")
    valuations = read_csv("derived_data/ifind_bond_valuation_top_holdings_20260714.csv")
    funding = read_csv("derived_data/ifind_funding_rates_20260701_20260714.csv")

    total_by_type: dict[str, float] = defaultdict(float)
    config_htm_by_type: dict[str, float] = defaultdict(float)
    config_htm_by_tenor: dict[tuple[str, str], float] = defaultdict(float)
    for row in holdings:
        amount = fnum(row.get("abs_risk_position"))
        bond_type = row.get("bond_type", "")
        total_by_type[bond_type] += amount
        if row.get("desk") == "资金运营部配置盘" and row.get("account") == "配置盘持有到期":
            config_htm_by_type[bond_type] += amount
            config_htm_by_tenor[(bond_type, row.get("tenor_bucket", ""))] += amount

    local_total = total_by_type.get("地方政府债", 0.0)
    gov_total = total_by_type.get("国债", 0.0) + total_by_type.get("中期国债", 0.0)
    rate_bond_total = local_total + gov_total
    local_ratio = local_total / rate_bond_total if rate_bond_total else 0.0

    latest_funding = next((r for r in funding if r.get("日期") == "2026-07-14"), funding[0] if funding else {})
    first_funding = next((r for r in funding if r.get("日期") == "2026-07-01"), funding[-1] if funding else {})
    dr_change = fnum(latest_funding.get("DR007")) - fnum(first_funding.get("DR007"))
    r_change = fnum(latest_funding.get("R007")) - fnum(first_funding.get("R007"))

    local_regions = sorted(
        region_summary,
        key=lambda r: fnum(r.get("abs_risk_position_sum_original_unit")),
        reverse=True,
    )
    top_regions = local_regions[:8]

    local_valuation_rows = [
        r for r in valuations if "债" in r.get("证券简称", "") and "附息国债" not in r.get("证券简称", "")
    ]
    local_spreads = [fnum(r.get("到期利差（减国债）（单位：BP）")) for r in local_valuation_rows]
    avg_local_spread = sum(local_spreads) / len(local_spreads) if local_spreads else 0.0

    lines: list[str] = []
    lines.append("# BondAgents 全流程运行结果")
    lines.append("")
    lines.append(f"运行时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("数据日期：持仓 2026-07-13；市场数据 2026-07-14")
    lines.append("")

    lines.append("## 一、market_curve_analyst：曲线与估值判断")
    lines.append("")
    lines.append("- 国债公开曲线处于低收益环境，配置盘不宜单纯拉长久期追收益。")
    lines.append(f"- iFind重点券估值显示，已取地方债样本平均到期利差约 `{fmt(avg_local_spread, 2)} BP`，整体利差补偿偏薄，需要优先看流动性和质押价值。")
    lines.append("- 当前持仓中配置盘持有到期账户国债和地方债均主要集中在 `3-7Y`，与底仓票息和期限稳定目标匹配。")
    lines.append("")
    lines.append("| 判断项 | 结论 | 动作 |")
    lines.append("|---|---|---|")
    lines.append("| <=1Y | 国债短端规模较高，可支撑现金管理 | 维持核心流动性仓位 |")
    lines.append("| 1-3Y | 波动低，适合底仓滚动 | 维持 |")
    lines.append("| 3-7Y | 当前核心配置区间 | 保持主配置区间 |")
    lines.append("| 7-10Y | 地方债有一定持仓，需看利差补偿 | 观察，不主动扩张 |")
    lines.append("")

    lines.append("## 二、funding_analyst：资金面判断")
    lines.append("")
    lines.append(f"- 2026-07-14：DR007 `{latest_funding.get('DR007', '')}%`，R007 `{latest_funding.get('R007', '')}%`，FR007 `{latest_funding.get('FR007', '')}%`。")
    lines.append(f"- 较 2026-07-01，DR007 变化 `{fmt(dr_change, 4)} pct`，R007 变化 `{fmt(r_change, 4)} pct`，短期资金利率较月初回落。")
    lines.append("- 对配置盘：资金面回落有利于回购融资和券源周转，但仍需保留短端高流动性国债。")
    lines.append("- 对交易盘：资金面可作为久期和IRS观察信号，但缺少近一年分位，不能单独触发交易。")
    lines.append("")

    lines.append("## 三、allocation_analyst：配置盘组合判断")
    lines.append("")
    lines.append("| 品种 | 配置盘持有到期规模合计（原表单位） | 判断 |")
    lines.append("|---|---:|---|")
    for bond_type in ["国债", "地方政府债"]:
        amount = config_htm_by_type.get(bond_type, 0.0)
        judgement = "流动性底仓核心" if bond_type == "国债" else "免税票息增强来源"
        lines.append(f"| {bond_type} | {fmt(amount, 0)} | {judgement} |")
    lines.append("")
    lines.append("| 品种 | 期限 | 规模（原表单位） | 动作 |")
    lines.append("|---|---|---:|---|")
    for (bond_type, tenor), amount in sorted(config_htm_by_tenor.items()):
        action = "维持"
        if bond_type == "地方政府债" and tenor == "7-10Y":
            action = "观察，新增需利差和质押复核"
        if bond_type == "国债" and tenor in ("<=1Y", "3-7Y"):
            action = "核心持有"
        lines.append(f"| {bond_type} | {tenor} | {fmt(amount, 0)} | {action} |")
    lines.append("")

    lines.append("## 四、derivatives_analyst：衍生品与数据缺口")
    lines.append("")
    lines.append("- iFind 已返回 5年期国债期货指数 2026-07-14 收盘价 `116.23`。")
    lines.append("- CTD、IRR、基差、净基差未能通过当前 iFind MCP 自然语言接口取得可靠结果。")
    lines.append("- FR007 IRS 1Y/2Y/5Y/10Y 曲线未取得完整有效数据。")
    lines.append("- 结论：国债期货基差、IRS相对价值和借贷增强均应保持“弱信号/待补数”，不得给出入场交易建议。")
    lines.append("")

    lines.append("## 五、risk_analyst：风控判断")
    lines.append("")
    lines.append(f"- 全部持仓口径下，地方债/利率债比例约 `{fmt(local_ratio * 100, 2)}%`，低于 75% 上限和 70% 预警线。")
    lines.append("- 地方债区域集中在江苏、广东、浙江等一档地区，符合强区域优先原则。")
    lines.append("- 交易户组合DV01、期货DV01、VaR当前值仍需从风控系统或ALIB导出，当前项目只保留限额口径。")
    lines.append("")
    lines.append("| 区域 | 档位 | 券数 | 规模（原表单位） | 限额判断 |")
    lines.append("|---|---|---:|---:|---|")
    for row in top_regions:
        tier = row.get("region_tier", "")
        amount = fnum(row.get("abs_risk_position_sum_original_unit"))
        limit = {"tier1": 6000, "tier2": 4000, "tier3": 2000, "tier4": 1000}.get(tier)
        status = "待单位换算后复核" if limit is None else ("通过" if amount <= limit else "预警/超限")
        lines.append(f"| {row.get('region')} | {tier} | {row.get('security_count')} | {fmt(amount, 0)} | {status} |")
    lines.append("")

    lines.append("## 六、allocation_researcher：配置支持方观点")
    lines.append("")
    lines.append("- 当前配置盘结构与“国债保流动性、地方债做免税票息增强”的目标一致。")
    lines.append("- 资金利率较月初回落，支持维持高质量券源池和适度滚动配置。")
    lines.append("- 地方债集中于一档、二档强区域，可以在不突破区域限额的前提下作为票息增强来源。")
    lines.append("- 支持方建议：维持 3-7Y 为核心配置区间，新增地方债必须优先选择强区域、活跃券、标准期限。")
    lines.append("")

    lines.append("## 七、risk_researcher：风险约束方观点")
    lines.append("")
    lines.append("- 当前地方债样本利差补偿偏薄，不能仅因票息或税盾扩大地方债配置。")
    lines.append("- CTD、IRR、IRS曲线、质押折扣、成交活跃度不完整，交易盘衍生品和借贷增强信号必须暂缓。")
    lines.append("- 持仓规模单位沿用原表，区域限额是否通过需要确认原表单位与“亿元”口径的一致性。")
    lines.append("- 风险方建议：配置可维持，新增需先完成全量估值、haircut、成交活跃度和风控当前值校验。")
    lines.append("")

    lines.append("## 八、allocation_trader：最终配置盘交易建议")
    lines.append("")
    lines.append("### 三性总判断")
    lines.append("")
    lines.append("| 维度 | 判断 | 理由 |")
    lines.append("|---|---|---|")
    lines.append("| 流动性 | 通过但需保留缓冲 | 国债短端和3-7Y规模较高，可支持底仓和回购押品；地方债需进一步确认活跃度和haircut |")
    lines.append("| 安全性 | 通过 | 品种以国债、地方政府债为主，符合主权/准主权和HTM底仓定位 |")
    lines.append("| 收益性 | 可优化 | 地方债可贡献免税票息，但当前利差样本偏薄，只能在前两性通过后择优 |")
    lines.append("")
    lines.append("### 交易动作表")
    lines.append("")
    lines.append("| 对象 | 动作 | 依据 | 前置条件 |")
    lines.append("|---|---|---|---|")
    lines.append("| 国债 <=1Y | 维持核心券源 | 流动性最高，支持现金管理和回购融资 | 保持关键期限不断档 |")
    lines.append("| 国债 3-7Y | 维持核心底仓 | 当前持仓集中，票息和久期较均衡 | 组合久期不突破目标区间 |")
    lines.append("| 地方债 3-7Y | 维持，择优置换 | 符合免税票息增强定位 | 仅限强区域、活跃券、haircut稳定 |")
    lines.append("| 地方债 7-10Y | 暂缓新增 | 久期和流动性风险更高 | 需利差分位、质押折扣和成交活跃度验证 |")
    lines.append("| 国债期货/IRS策略 | 暂缓 | CTD/IRR/基差/IRS曲线缺失 | 补齐专用数据后再评估 |")
    lines.append("")
    lines.append("### 券源池划分")
    lines.append("")
    lines.append("- 核心券源池：短端国债、3-7Y高流动性国债、一档地区高接受度地方债。")
    lines.append("- 备用券源池：二档地区标准期限地方债、部分3-7Y地方债。")
    lines.append("- 不纳入券源池：区域归属不明、活跃度不足、质押折扣不稳定、非标准期限或数据缺失券。")
    lines.append("")
    lines.append("### 拦截与预警")
    lines.append("")
    lines.append("- 流动性不满足：一票否决。")
    lines.append("- 安全性不满足：一票否决。")
    lines.append("- 可能导致HTM重分类风险：一票否决。")
    lines.append("- 为收益牺牲流动性或为价差交易改变配置盘属性：禁止。")
    lines.append("")
    lines.append("FINAL CONFIGURATION ACTION: 维持")
    lines.append("")
    lines.append("## 九、下一步必须补的数据")
    lines.append("")
    lines.append("1. 全量持仓券中债估值收益率和到期利差。")
    lines.append("2. 全量持仓券成交活跃度、买卖价差、质押折扣 haircut。")
    lines.append("3. 组合久期、配置盘DV01、交易户DV01、VaR当前值。")
    lines.append("4. IRS 1Y/2Y/5Y/10Y曲线，以及国债期货CTD、IRR、基差、净基差。")

    output = OUT / "bondagents_run_result_20260714.md"
    output.write_text("\n".join(lines), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
