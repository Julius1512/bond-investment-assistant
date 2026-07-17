from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
DATA = ROOT / "全部数据" / "数据" / "00_全量数据汇总"
OUT.mkdir(exist_ok=True)


def read_csv(relative_path: str) -> list[dict[str, str]]:
    path = ROOT / relative_path
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def fnum(value: str | int | float | None) -> float:
    if value in (None, ""):
        return 0.0
    try:
        return float(str(value).replace(",", "").strip())
    except ValueError:
        return 0.0


def fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


def extract_ifind_text(payload: dict[str, Any]) -> str:
    try:
        content = payload["result"]["data"]["result"]["content"]
    except (KeyError, TypeError):
        return ""
    texts: list[str] = []
    for item in content:
        raw = item.get("text", "")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            texts.append(raw)
            continue
        data = parsed.get("data", {})
        if isinstance(data, dict):
            texts.append(str(data.get("answer") or data.get("text") or data.get("data") or ""))
        else:
            texts.append(str(data))
    return "\n".join(text for text in texts if text)


def generate_macro_analyst_report(trade_date: str = "2026-07-16") -> Path:
    holdings = read_csv("derived_data/holdings_20260713_enriched.csv")
    tenor_summary = read_csv("derived_data/holdings_summary_by_account_asset_tenor.csv")

    macro_text = extract_ifind_text(
        read_json(DATA / "ifind_macro_fundamental_indicators_202401_202606.json")
    )
    policy_text = extract_ifind_text(
        read_json(DATA / "ifind_policy_bond_news_20260701_20260716.json")
    )
    supply_text = extract_ifind_text(
        read_json(DATA / "ifind_supply_demand_gov_local_bond_issuance_202607.json")
    )
    funding_text = extract_ifind_text(
        read_json(DATA / "ifind_funding_rates_20260701_20260716.json")
    )
    sentiment_text = extract_ifind_text(
        read_json(DATA / "ifind_sentiment_bond_market_news_20260701_20260716.json")
    )
    futures_text = extract_ifind_text(
        read_json(DATA / "ifind_bond_futures_market_20260716.json")
    )

    config_htm_by_type: dict[str, float] = defaultdict(float)
    config_htm_by_tenor: dict[tuple[str, str], float] = defaultdict(float)
    for row in holdings:
        if row.get("desk") == "资金运营部配置盘" and row.get("account") == "配置盘持有到期":
            amount = fnum(row.get("abs_risk_position"))
            bond_type = row.get("bond_type", "")
            tenor = row.get("tenor_bucket", "")
            config_htm_by_type[bond_type] += amount
            config_htm_by_tenor[(bond_type, tenor)] += amount

    gov = config_htm_by_type.get("国债", 0.0)
    local = config_htm_by_type.get("地方政府债", 0.0)
    total = gov + local
    local_ratio = local / total if total else 0.0

    dr_715 = re.search(r"2026-07-15\|([0-9.]+)\|([0-9.]+)\|([0-9.]+)", funding_text)
    fr_716 = re.search(r"2026-07-16\|\s*\|([0-9.]+)\|", funding_text)
    dr = dr_715.group(1) if dr_715 else "待补"
    fr = fr_716.group(1) if fr_716 else "待补"
    r007 = dr_715.group(3) if dr_715 else "待补"

    lines: list[str] = []
    lines.append(f"# {trade_date} 五因素宏观分析师报告")
    lines.append("")
    lines.append(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("说明：本报告只调用分析师层视角，不包含研究员辩论和交易 Agent 审批单。")
    lines.append("")

    lines.append("## 一、基本面分析师")
    lines.append("")
    lines.append("- 基本面对利率债仍偏支撑，但当前宏观补数口径偏期末，不能替代月度跟踪。")
    lines.append("- 可用数据覆盖 GDP、CPI、PPI、制造业 PMI、社融存量同比、M2 同比等变量；其中 2026 年 GDP 和社融字段仍有缺口。")
    lines.append("- 对配置盘含义：维持利率债底仓逻辑成立，但不宜仅凭基本面明显拉长久期。")
    lines.append("")
    lines.append("| 变量 | 当前判断 | 债券含义 |")
    lines.append("|---|---|---|")
    lines.append("| 增长 | 温和增长，2026 年更细数据待补 | 利率下行空间受限但底仓配置仍有支撑 |")
    lines.append("| 通胀 | CPI 低位，PPI 有回升迹象 | 低通胀利好债券，PPI 回升需观察 |")
    lines.append("| 信用 | 社融字段不完整 | 不能仅凭当前数据判断信用扩张强弱 |")
    lines.append("")

    lines.append("## 二、政策面分析师")
    lines.append("")
    lines.append("- 政策面关键词是财政货币协同、流动性合理充裕、地方债风险治理和专项债发行使用管理。")
    lines.append("- 对配置盘：政策环境支持高等级利率债和强区域地方债配置，但必须遵守 HTM 稳定性、区域限额和流动性要求。")
    lines.append("- 对交易盘：政策面是稳定器，不是强烈单边做多信号。")
    lines.append("")
    lines.append("| 政策变量 | 投资影响 | 复核事项 |")
    lines.append("|---|---|---|")
    lines.append("| 货币政策 | 支持资金平稳 | 央行公告和公开市场操作 |")
    lines.append("| 财政政策 | 地方债供给仍是重要变量 | 财政部发行计划 |")
    lines.append("| 风控监管 | 约束配置边界 | 限额、DV01、HTM 重分类风险 |")
    lines.append("")

    lines.append("## 三、供求面分析师")
    lines.append("")
    lines.append(f"- 配置盘持有到期账户国债约 `{fmt(gov, 0)}`，地方政府债约 `{fmt(local, 0)}`，地方债占比约 `{fmt(local_ratio * 100, 2)}%`。")
    lines.append("- 持仓集中在国债 <=1Y、国债 3-7Y、地方债 3-7Y，符合流动性底仓和票息增强并重的配置目标。")
    lines.append("- iFinD 对 2026 年 7 月国债/地方债发行和净融资查询未返回完整有效表格，发行端暂不能形成强判断。")
    lines.append("")
    lines.append("| 品种 | 期限 | 规模 | 建议 |")
    lines.append("|---|---|---:|---|")
    for (bond_type, tenor), amount in sorted(config_htm_by_tenor.items()):
        action = "维持"
        if bond_type == "地方政府债" and tenor == "7-10Y":
            action = "观察，新增需利差和流动性复核"
        elif bond_type == "国债" and tenor in ("<=1Y", "3-7Y"):
            action = "核心持有"
        lines.append(f"| {bond_type} | {tenor} | {fmt(amount, 0)} | {action} |")
    lines.append("")

    lines.append("## 四、资金面分析师")
    lines.append("")
    lines.append(f"- 最新可用资金数据：DR007 `{dr}%`（2026-07-15），R007 `{r007}%`（2026-07-15），FR007 `{fr}%`（2026-07-16）。")
    lines.append("- 较 7 月初资金价格回落，但税期扰动下短端情绪仍有边际收敛。")
    lines.append("- 对配置盘：保留短端国债和现金流缓冲；对交易盘：资金面只能作为辅助信号。")
    lines.append("")
    lines.append("| 指标 | 最新可用值 | 策略含义 |")
    lines.append("|---|---:|---|")
    lines.append(f"| DR007 | {dr}% | 观察短端资金压力 |")
    lines.append(f"| R007 | {r007}% | 观察非银融资环境 |")
    lines.append(f"| FR007 | {fr}% | IRS 观察变量，仍需补 IRS 曲线 |")
    lines.append("")

    lines.append("## 五、情绪面分析师")
    lines.append("")
    lines.append("- 新闻显示债市情绪偏谨慎观望，短端受资金面扰动压制，长端和超长端存在结构性博弈。")
    lines.append("- 国债期货 2026-07-16 查询结果疑似误识别，不能作为有效 T/TF/TL 行情。")
    lines.append("- CTD、IRR、净基差仍缺失，因此情绪面只能标记为弱信号，不能形成强交易建议。")
    lines.append("")
    lines.append("| 情绪指标 | 当前表现 | 策略含义 |")
    lines.append("|---|---|---|")
    lines.append("| 债市新闻 | 谨慎观望 | 配置盘不追涨 |")
    lines.append("| 资金情绪 | 税期略紧 | 保留流动性缓冲 |")
    lines.append("| 国债期货 | 数据误识别 | 暂不作为入场依据 |")
    lines.append("")

    lines.append("## 六、综合结论")
    lines.append("")
    lines.append("五因素综合看，当前环境是：基本面支撑、政策偏稳、供求端发行数据不足、资金不紧但边际扰动、情绪谨慎观望。配置盘宜维持高流动性国债底仓和强区域地方债观察，交易盘不宜基于当前期货/IRS/基差数据生成强信号。")
    lines.append("")

    lines.append("## 七、数据缺口")
    lines.append("")
    lines.append("1. 月度 CPI、PPI、PMI、社融、M2 和季度 GDP 序列。")
    lines.append("2. 国债和地方债发行日历、发行规模、净融资和到期偿还。")
    lines.append("3. 2026-07-16 DR007、R007 完整值。")
    lines.append("4. 国债期货 T/TF/TL 正确行情、CTD、IRR、净基差。")
    lines.append("5. IRS 曲线、质押折扣 haircut、成交活跃度。")

    date_token = trade_date.replace("-", "")
    output = OUT / f"五因素宏观分析师报告_{date_token}.md"
    output.write_text("\n".join(lines), encoding="utf-8")
    return output


def main() -> None:
    path = generate_macro_analyst_report()
    print(path)


if __name__ == "__main__":
    main()
