from __future__ import annotations

import csv
import html
from datetime import datetime
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "derived_data"


def _read_csv(path: Path) -> list[list[str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def _to_float(value: str) -> float | None:
    try:
        if value is None or str(value).strip() == "":
            return None
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def _polyline(points: Iterable[tuple[float, float]], color: str) -> str:
    encoded = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{encoded}" fill="none" stroke="{color}" stroke-width="2.4" />'


def _svg_shell(width: int, height: int, title: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="100%" height="100%" fill="#ffffff"/>
  <text x="24" y="32" font-family="Arial, 'Microsoft YaHei', sans-serif" font-size="18" font-weight="700" fill="#18231f">{html.escape(title)}</text>
  {body}
</svg>
"""


def _line_chart(title: str, series: list[dict], out: Path) -> bool:
    if not series or not series[0].get("values"):
        return False
    width, height = 860, 360
    left, right, top, bottom = 64, 24, 58, 58
    plot_w, plot_h = width - left - right, height - top - bottom
    values = [v for item in series for v in item["values"] if v is not None]
    if not values:
        return False
    lo, hi = min(values), max(values)
    if lo == hi:
        lo -= 0.1
        hi += 0.1
    pad = (hi - lo) * 0.12
    lo -= pad
    hi += pad
    count = max(len(series[0]["labels"]), 1)

    def x_at(i: int) -> float:
        return left + (plot_w * i / max(count - 1, 1))

    def y_at(v: float) -> float:
        return top + (hi - v) / (hi - lo) * plot_h

    colors = ["#1f8f6a", "#3155a4", "#c17a2c", "#8b4bb3", "#b23a48"]
    parts = [
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#d8e0dc" />',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#d8e0dc" />',
    ]
    for frac in (0, 0.25, 0.5, 0.75, 1):
        y = top + plot_h * frac
        val = hi - (hi - lo) * frac
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="#eef2f0" />')
        parts.append(f'<text x="16" y="{y + 4:.1f}" font-family="Arial" font-size="11" fill="#68756f">{val:.2f}</text>')
    labels = series[0]["labels"]
    for i in range(count):
        if i in {0, count - 1} or count <= 8 or i % 3 == 0:
            parts.append(
                f'<text x="{x_at(i):.1f}" y="{height - 24}" font-family="Arial" font-size="11" text-anchor="middle" fill="#68756f">{html.escape(labels[i])}</text>'
            )
    for idx, item in enumerate(series):
        points = [(x_at(i), y_at(v)) for i, v in enumerate(item["values"]) if v is not None]
        if len(points) >= 2:
            color = colors[idx % len(colors)]
            parts.append(_polyline(points, color))
            lx = left + 12 + idx * 150
            parts.append(f'<rect x="{lx}" y="42" width="12" height="12" fill="{color}" rx="2" />')
            parts.append(
                f'<text x="{lx + 18}" y="52" font-family="Arial, Microsoft YaHei, sans-serif" font-size="12" fill="#33423c">{html.escape(item["name"])}</text>'
            )
    out.write_text(_svg_shell(width, height, title, "\n  ".join(parts)), encoding="utf-8")
    return True


def _bar_chart(title: str, labels: list[str], values: list[float], out: Path, unit: str = "") -> bool:
    if not labels or not values:
        return False
    width, height = 860, 360
    left, right, top, bottom = 64, 24, 58, 72
    plot_w, plot_h = width - left - right, height - top - bottom
    min_v = min(min(values), 0)
    max_v = max(max(values), 0.1)
    span = max_v - min_v
    if span == 0:
        span = 1
    baseline = top + (max_v - 0) / span * plot_h
    bar_gap = 14
    bar_w = max(22, (plot_w - bar_gap * (len(values) - 1)) / len(values))
    parts = [
        f'<line x1="{left}" y1="{baseline:.1f}" x2="{left + plot_w}" y2="{baseline:.1f}" stroke="#d8e0dc" />',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#d8e0dc" />',
    ]
    for i, (label, value) in enumerate(zip(labels, values)):
        x = left + i * (bar_w + bar_gap)
        y_value = top + (max_v - value) / span * plot_h
        y = min(y_value, baseline)
        h = abs(baseline - y_value)
        color = "#1f8f6a" if value >= 0 else "#b23a48"
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" fill="{color}" rx="3" />')
        text_y = y - 7 if value >= 0 else y + h + 16
        parts.append(
            f'<text x="{x + bar_w / 2:.1f}" y="{text_y:.1f}" font-family="Arial" font-size="12" text-anchor="middle" fill="#33423c">{value:g}{html.escape(unit)}</text>'
        )
        parts.append(
            f'<text x="{x + bar_w / 2:.1f}" y="{height - 34}" font-family="Arial, Microsoft YaHei, sans-serif" font-size="12" text-anchor="middle" fill="#68756f">{html.escape(label)}</text>'
        )
    out.write_text(_svg_shell(width, height, title, "\n  ".join(parts)), encoding="utf-8")
    return True


def _allocation_chart(amount: float, out: Path) -> bool:
    labels = ["货币基金", "国债1-3Y", "国债5-7Y", "国债10Y+", "地方债5-7Y", "地方债10-20Y"]
    weights = [15, 15, 30, 5, 25, 10]
    values = [round(amount * w / 100, 2) for w in weights]
    return _bar_chart(f"新增资金配置金额测算（{amount:g}亿元）", labels, values, out, "亿")


def _ncd_chart(out: Path) -> bool:
    rows = _read_csv(DERIVED / "ifind_gap_ncd_aaa_curve_20260701_20260716.csv")
    if len(rows) < 2:
        return False
    data = list(reversed(rows[1:]))
    labels = [row[0][5:] for row in data]
    names = ["1M", "3M", "6M", "1Y"]
    series = []
    for col, name in enumerate(names, start=1):
        series.append({"name": f"AAA NCD {name}", "labels": labels, "values": [_to_float(row[col]) for row in data]})
    return _line_chart("AAA同业存单到期收益率曲线", series, out)


def _irs_chart(out: Path) -> bool:
    rows = _read_csv(DERIVED / "ifind_gap_irs_fr007_curve_20260716.csv")
    if len(rows) < 2:
        return False
    row = rows[1]
    labels = ["1Y均值", "2Y均值", "5Y均值", "10Y报买"]
    values = [_to_float(row[2]), _to_float(row[3]), _to_float(row[4]), _to_float(row[1])]
    if any(v is None for v in values):
        return False
    return _bar_chart("FR007 IRS曲线（2026-07-16）", labels, [float(v) for v in values], out, "%")


def _macro_chart(out: Path) -> bool:
    rows = _read_csv(DERIVED / "ifind_gap_macro_activity_detail_202606.csv")
    if len(rows) < 2:
        return False
    row = rows[1]
    labels = ["固投", "出口", "进口", "社零"]
    values = [_to_float(row[i]) for i in range(1, 5)]
    if any(v is None for v in values):
        return False
    return _bar_chart("2026年6月宏观活动同比", labels, [float(v) for v in values], out, "%")


def _fiscal_chart(out: Path) -> bool:
    rows = _read_csv(DERIVED / "ifind_gap_fiscal_fund_income_202606.csv")
    if len(rows) < 2:
        return False
    data = list(reversed(rows[1:]))
    labels = [row[0][5:] for row in data]
    series = [
        {"name": "政府性基金收入累计同比", "labels": labels, "values": [_to_float(row[1]) for row in data]},
        {"name": "政府性基金支出累计同比", "labels": labels, "values": [_to_float(row[2]) for row in data]},
    ]
    return _line_chart("政府性基金收支累计同比", series, out)


def build_report_charts(amount: float, output_dir: Path) -> list[str]:
    """Create chart SVGs for final allocation reports and return Markdown lines."""

    chart_dir = output_dir / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    specs = [
        ("新增配置金额", f"allocation_{stamp}.svg", lambda p: _allocation_chart(amount, p)),
        ("AAA同业存单曲线", f"ncd_aaa_{stamp}.svg", _ncd_chart),
        ("FR007 IRS曲线", f"irs_fr007_{stamp}.svg", _irs_chart),
        ("宏观活动同比", f"macro_activity_{stamp}.svg", _macro_chart),
        ("政府性基金收支", f"fiscal_fund_{stamp}.svg", _fiscal_chart),
    ]
    lines: list[str] = []
    for title, filename, builder in specs:
        path = chart_dir / filename
        if builder(path):
            lines.extend([f"### {title}", "", f"![{title}](charts/{filename})", ""])
    return lines
