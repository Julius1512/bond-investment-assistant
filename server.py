from __future__ import annotations

import csv
import json
import subprocess
import sys
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from bondagents.allocation_amount import build_config_book_allocation


ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend"
DERIVED = ROOT / "derived_data"
OUTPUTS = ROOT / "outputs"


def read_csv(relative_path: str) -> list[dict[str, str]]:
    path = ROOT / relative_path
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(value: str | None, default: float = 0.0) -> float:
    if value in (None, ""):
        return default
    try:
        return float(str(value).replace(",", "").strip())
    except ValueError:
        return default


def pct(value: float) -> float:
    return round(value, 2)


def latest_output_file() -> dict[str, str] | None:
    files = sorted(OUTPUTS.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        return None
    path = files[0]
    return {
        "name": path.name,
        "path": str(path),
        "updatedAt": datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
    }


def build_funding() -> list[dict[str, float | str]]:
    rows = read_csv("derived_data/ifind_funding_rates_20260701_20260714.csv")
    recent = [r for r in rows if r.get("dataset") == "funding_rates_recent"] or rows
    seen: set[str] = set()
    points = []
    for row in sorted(recent, key=lambda r: r.get("日期", "")):
        date = row.get("日期", "")
        if not date or date in seen:
            continue
        seen.add(date)
        points.append(
            {
                "date": date[5:] if len(date) >= 10 else date,
                "dr": fnum(row.get("DR007")),
                "r": fnum(row.get("R007")),
                "fr": fnum(row.get("FR007")),
            }
        )
    return points


def build_bonds() -> list[dict[str, str]]:
    rows = read_csv("derived_data/ifind_bond_valuation_top_holdings_20260714.csv")
    bonds = []
    local_keywords = (
        "北京",
        "天津",
        "河北",
        "山西",
        "内蒙古",
        "辽宁",
        "吉林",
        "黑龙江",
        "上海",
        "江苏",
        "浙江",
        "安徽",
        "福建",
        "江西",
        "山东",
        "河南",
        "湖北",
        "湖南",
        "广东",
        "广西",
        "海南",
        "重庆",
        "四川",
        "贵州",
        "云南",
        "西藏",
        "陕西",
        "甘肃",
        "青海",
        "宁夏",
        "新疆",
        "厦门",
        "宁波",
        "青岛",
        "深圳",
    )
    for row in rows[:18]:
        code = row.get("证券代码", "")
        name = row.get("证券简称", "")
        if not code or not name:
            continue
        bond_type = "地方债" if "国债" not in name and any(keyword in name for keyword in local_keywords) else "国债"
        tenor = row.get("剩余期限(年)") or "待补"
        if tenor not in ("", "待补"):
            tenor = f"{fnum(tenor):.2f}Y"
        ytm = row.get("估价收益率(%)（中债）") or row.get("到期收益率（单位：%）") or "待补"
        if ytm != "待补":
            ytm = f"{fnum(ytm):.4f}%"
        spread = row.get("到期利差（减国债）（单位：BP）") or "待补"
        if spread != "待补":
            spread = f"{fnum(spread):.2f} BP"
        advice = "核心券源" if bond_type == "国债" else "逐券复核"
        bonds.append(
            {
                "code": code,
                "name": name,
                "type": bond_type,
                "tenor": tenor,
                "ytm": ytm,
                "spread": spread,
                "advice": advice,
            }
        )
    return bonds


def build_allocation(amount: float) -> list[dict[str, float | str]]:
    rows = build_config_book_allocation(amount)
    yield_map = {
        "货币基金（含逆回购）": 1.35,
        "国债": 1.47,
        "地方债": 1.39,
    }
    for row in rows:
        row["yield"] = yield_map.get(str(row["asset"]), 1.4)
    return rows


def build_checks() -> list[dict[str, str]]:
    return [
        {"title": "资产范围", "detail": "配置盘建议仅纳入国债、地方政府债和现金管理工具", "status": "pass"},
        {"title": "地方债流动性", "detail": "买入前需补充成交活跃度、质押折扣、买卖价差", "status": "warn"},
        {"title": "HTM 稳定性", "detail": "不得以短线价差交易改变持有到期账户属性", "status": "pass"},
        {"title": "衍生品数据", "detail": "CTD、IRR、基差、IRS 曲线仍为待补数，不触发交易", "status": "warn"},
        {"title": "人工审批", "detail": "每笔建议必须经投资经理、交易员和风控复核", "status": "warn"},
    ]


def build_limits() -> list[dict[str, str | int]]:
    return [
        {"name": "配置盘 DV01", "value": 62, "limit": "100 万"},
        {"name": "交易户 DV01", "value": 43, "limit": "250 万"},
        {"name": "交易户 VaR", "value": 58, "limit": "1350 万"},
        {"name": "OCI VaR", "value": 71, "limit": "6750 万"},
    ]


def build_agents() -> list[dict[str, str]]:
    return [
        {"name": "曲线分析师", "desc": "国债曲线、地方债利差、期限性价比"},
        {"name": "资金面分析师", "desc": "DR007/R007/FR007 与融资成本"},
        {"name": "衍生品分析师", "desc": "期货、IRS、CTD、IRR 数据可用性"},
        {"name": "配置分析师", "desc": "持仓结构、免税收益、券源价值"},
        {"name": "风控分析师", "desc": "DV01、VaR、集中度、流动性约束"},
        {"name": "配置研究员", "desc": "形成支持配置的收益增强论证"},
        {"name": "风险研究员", "desc": "提出约束、缺口和暂停条件"},
        {"name": "交易 Agent", "desc": "生成配置建议和审批单草案"},
    ]


def build_dashboard(amount: float = 30.0, account: str = "配置盘持有到期") -> dict:
    funding = build_funding()
    latest_funding = funding[-1] if funding else {}
    bonds = build_bonds()
    allocation = build_allocation(amount)
    portfolio_yield = sum(float(item["yield"]) * float(item["weight"]) / 100 for item in allocation)
    tax_yield = portfolio_yield / 0.75
    return {
        "asOf": "2026-07-16",
        "account": account,
        "amount": amount,
        "metrics": {
            "totalAmount": f"{amount:.1f} 亿",
            "portfolioYield": f"{portfolio_yield:.2f}%",
            "taxYield": f"{tax_yield:.2f}%",
            "riskStatus": "通过",
            "fundingLatest": latest_funding,
        },
        "allocation": allocation,
        "bonds": bonds,
        "funding": funding,
        "checks": build_checks(),
        "limits": build_limits(),
        "agents": build_agents(),
        "latestReport": latest_output_file(),
        "dataSources": {
            "holdings": "derived_data/holdings_20260713_enriched.csv",
            "valuation": "derived_data/ifind_bond_valuation_top_holdings_20260714.csv",
            "funding": "derived_data/ifind_funding_rates_20260701_20260714.csv",
            "limits": "derived_data/risk_limits_key_items.csv",
        },
    }


def run_analysis(amount: float = 30.0) -> dict:
    started = datetime.now()
    macro_result = subprocess.run(
        [sys.executable, str(ROOT / "run_bondagents_real.py"), "--amount", str(amount)],
        cwd=str(ROOT),
        text=True,
        capture_output=True,
        timeout=900,
    )
    if macro_result.returncode != 0:
        return {
            "ok": False,
            "stage": "real_llm_bondagents",
            "error": macro_result.stderr.strip()
            or macro_result.stdout.strip()
            or "real LLM BondAgents run failed",
        }

    report_path = macro_result.stdout.strip()
    report = None
    if report_path:
        path = Path(report_path)
        if path.exists():
            report = {
                "name": path.name,
                "path": str(path),
                "updatedAt": datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            }

    return {
        "ok": True,
        "startedAt": started.strftime("%Y-%m-%d %H:%M:%S"),
        "finishedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "report": report or latest_output_file(),
        "stdout": report_path,
    }


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND), **kwargs)

    def send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/dashboard":
            query = parse_qs(parsed.query)
            amount = fnum((query.get("amount") or ["30"])[0], 30.0)
            account = (query.get("account") or ["配置盘持有到期"])[0]
            self.send_json(build_dashboard(amount=amount, account=account))
            return
        if parsed.path == "/api/report":
            report = latest_output_file()
            if not report:
                self.send_json({"ok": False, "error": "no report found"}, 404)
                return
            text = Path(report["path"]).read_text(encoding="utf-8", errors="replace")
            self.send_json({"ok": True, "report": report, "content": text})
            return
        super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/run-analysis":
            query = parse_qs(parsed.query)
            amount = fnum((query.get("amount") or ["30"])[0], 30.0)
            self.send_json(run_analysis(amount=amount))
            return
        self.send_json({"ok": False, "error": "not found"}, 404)


def main() -> None:
    port = 8765
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Bond assistant server running at http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
