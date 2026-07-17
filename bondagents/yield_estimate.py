from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "derived_data"


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def _num(value: str | None) -> float | None:
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def _avg(values: list[float | None]) -> float | None:
    clean = [v for v in values if v is not None]
    if not clean:
        return None
    return sum(clean) / len(clean)


def _latest_ncd_1m() -> float | None:
    rows = _read_csv(DERIVED / "ifind_gap_ncd_aaa_curve_20260701_20260716.csv")
    if not rows:
        return None
    first = rows[0]
    for key, value in first.items():
        if "1" in key and ("月" in key or "鏈" in key):
            parsed = _num(value)
            if parsed is not None:
                return parsed
    return None


def _bond_yields() -> tuple[list[tuple[float | None, float]], list[tuple[float | None, float]]]:
    rows = _read_csv(DERIVED / "ifind_bond_valuation_top_holdings_20260714.csv")
    gov: list[tuple[float | None, float]] = []
    local: list[tuple[float | None, float]] = []
    for row in rows:
        name = row.get("证券简称", "")
        ytm = _num(row.get("估价收益率(%)（中债）")) or _num(row.get("到期收益率（单位：%）"))
        tenor = _num(row.get("剩余期限(年)"))
        if ytm is None:
            continue
        target = gov if "国债" in name else local
        target.append((tenor, ytm))
    return gov, local


def _bucket_avg(items: list[tuple[float | None, float]], lo: float, hi: float) -> float | None:
    values = [ytm for tenor, ytm in items if tenor is not None and lo <= tenor <= hi]
    return _avg(values)


def build_yield_estimate_markdown(amount: float) -> str:
    """Build a deterministic yield estimate for the final allocation proposal.

    The estimate is intentionally conservative and uses only local data already
    downloaded into derived_data. It is not a trade guarantee or valuation model.
    """

    ncd_1m = _latest_ncd_1m()
    gov, local = _bond_yields()

    money_yield = ncd_1m or 1.40
    gov_1_3 = _bucket_avg(gov, 1, 3) or _avg([ytm for _, ytm in gov]) or 1.25
    gov_5_7 = _bucket_avg(gov, 4.5, 7.5) or _avg([ytm for _, ytm in gov]) or 1.45
    gov_long = _bucket_avg(gov, 7.5, 40) or max(gov_5_7, 1.55)
    local_5_7 = _bucket_avg(local, 4.5, 7.5) or _avg([ytm for _, ytm in local]) or (gov_5_7 + 0.05)
    local_long = _bucket_avg(local, 7.5, 25) or max(local_5_7, gov_long + 0.05)

    buckets = [
        ("货币基金/逆回购", 15.0, money_yield, "用AAA NCD 1M作现金管理收益率保守替代"),
        ("国债 1-3Y", 15.0, gov_1_3, "用重点国债中债估值收益率均值"),
        ("国债 5-7Y", 30.0, gov_5_7, "用重点国债中债估值收益率均值"),
        ("国债 10Y+/30Y", 5.0, gov_long, "样本不足时用中长端国债邻近估算"),
        ("地方债 强省5-7Y", 25.0, local_5_7, "用重点地方债中债估值收益率均值"),
        ("地方债 强省10-20Y", 10.0, local_long, "样本不足时用地方债中端/国债长端加点估算"),
    ]
    portfolio_yield = sum(weight * yld for _, weight, yld, _ in buckets) / 100
    annual_income = amount * portfolio_yield / 100

    lines = [
        "## 收益率预估",
        "",
        f"- 组合静态收益率预估：**{portfolio_yield:.2f}%**",
        f"- 对应年化票息/收益测算：**{annual_income:.2f} 亿元/年**（按新增配置资金 {amount:g} 亿元测算）",
        "- 口径说明：基于当前配置权重、中债估值收益率、AAA NCD曲线和可用重点券样本进行静态测算；未计入资本利得、税收差异、交易冲击、再投资收益和久期波动。",
        "",
        "| 品类 | 权重 | 估算收益率 | 金额 | 年化收益贡献 | 依据 |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for name, weight, yld, note in buckets:
        bucket_amount = amount * weight / 100
        contribution = bucket_amount * yld / 100
        lines.append(
            f"| {name} | {weight:.0f}% | {yld:.2f}% | {bucket_amount:.2f}亿 | {contribution:.3f}亿 | {note} |"
        )
    lines.extend(
        [
            "",
            "风险提示：该收益率是配置前测算值，不构成保本或收益承诺；若后续补齐逐券发行利率、地方债免税等价收益、货基真实七日年化和全量持仓DV01，应重新估算。",
            "",
        ]
    )
    return "\n".join(lines)
