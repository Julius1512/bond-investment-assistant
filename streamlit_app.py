from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import streamlit as st

from bondagents.agents.analysts import (
    create_fundamental_analyst,
    create_funding_analyst,
    create_policy_analyst,
    create_sentiment_analyst,
    create_supply_demand_analyst,
)
from bondagents.agents.researchers import (
    create_allocation_researcher,
    create_bearish_macro_researcher,
    create_bullish_macro_researcher,
    create_macro_debate_moderator,
    create_risk_researcher,
)
from bondagents.agents.traders import create_allocation_trader
from bondagents.allocation_amount import build_config_book_allocation
from bondagents.charts import build_report_charts
from bondagents.llm_client import create_llm_from_env
from bondagents.reporting import write_researcher_insight_report
from bondagents.yield_estimate import build_yield_estimate_markdown
from run_macro_analyst_report import generate_macro_analyst_report
from run_trader_real_fast import run as run_fast_trader


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


def init_state(amount: float) -> dict:
    return {
        "topic": "AI债券投资策略",
        "trade_date": "2026-07-16",
        "account": "自有资金配置盘",
        "objective": "基于五因素宏观研究和多空辩论，形成国债、地方债、货币基金三元池配置建议",
        "allocation_amount_billion": amount,
        "messages": [],
        "macro_debate_state": {
            "history": "",
            "bullish_history": "",
            "bearish_history": "",
            "current_response": "",
            "count": 0,
        },
        "investment_debate_state": {
            "history": "",
            "allocation_history": "",
            "risk_history": "",
            "current_response": "",
            "count": 0,
        },
    }


def write_full_report(state: dict) -> Path:
    amount = float(state.get("allocation_amount_billion", 30))
    amount_token = str(amount).rstrip("0").rstrip(".")
    output = OUT / f"Streamlit配置盘投资策略报告_{amount_token}亿.md"
    lines = [
        f"# 配置盘投资策略报告（{amount_token}亿）",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 图表概览",
        "",
        *build_report_charts(amount, OUT),
        build_yield_estimate_markdown(amount),
        "## 一、分析师报告",
        "",
        "### 基本面",
        state.get("fundamental_report", ""),
        "",
        "### 政策面",
        state.get("policy_report", ""),
        "",
        "### 供求面",
        state.get("supply_demand_report", ""),
        "",
        "### 资金面",
        state.get("funding_report", ""),
        "",
        "### 情绪面",
        state.get("sentiment_report", ""),
        "",
        "## 二、宏观多空辩论",
        "",
        state.get("macro_debate_summary", ""),
        "",
        "## 三、配置盘交易员建议",
        "",
        state.get("allocation_trade_proposal", ""),
    ]
    output.write_text("\n".join(lines), encoding="utf-8")
    return output


def run_full_pipeline(amount: float, progress, log_box) -> Path:
    llm = create_llm_from_env()
    state = init_state(amount)
    analyst_steps = [
        ("基本面分析师", create_fundamental_analyst),
        ("政策面分析师", create_policy_analyst),
        ("供求面分析师", create_supply_demand_analyst),
        ("资金面分析师", create_funding_analyst),
        ("情绪面分析师", create_sentiment_analyst),
    ]
    sequential_steps = [
        ("偏多宏观研究员", lambda s: create_bullish_macro_researcher(llm)(s)),
        ("偏空宏观研究员", lambda s: create_bearish_macro_researcher(llm)(s)),
        ("偏多研究员再回应", lambda s: create_bullish_macro_researcher(llm)(s)),
        ("宏观辩论主持人", lambda s: create_macro_debate_moderator(llm)(s)),
        ("配置支持方研究员", lambda s: create_allocation_researcher(llm)(s)),
        ("风险约束方研究员", lambda s: create_risk_researcher(llm)(s)),
        ("配置盘交易员", lambda s: create_allocation_trader(llm)(s)),
    ]
    messages: list[str] = []
    total = len(analyst_steps) + len(sequential_steps)

    messages.append(f"{datetime.now().strftime('%H:%M:%S')} 并行启动：五因素分析师")
    log_box.markdown(
        '<div class="timeline">' + "".join(f"<div>{line}</div>" for line in messages) + "</div>",
        unsafe_allow_html=True,
    )
    completed = 0
    analyst_input = dict(state)
    with ThreadPoolExecutor(max_workers=len(analyst_steps)) as executor:
        future_map = {
            executor.submit(factory(llm), analyst_input): name
            for name, factory in analyst_steps
        }
        for future in as_completed(future_map):
            name = future_map[future]
            state.update(future.result())
            completed += 1
            messages.append(f"{datetime.now().strftime('%H:%M:%S')} 完成：{name}")
            log_box.markdown(
                '<div class="timeline">' + "".join(f"<div>{line}</div>" for line in messages) + "</div>",
                unsafe_allow_html=True,
            )
            progress.progress(completed / total, text=f"{name} 完成 ({completed}/{total})")

    for name, fn in sequential_steps:
        index = completed + 1
        messages.append(f"{datetime.now().strftime('%H:%M:%S')} 运行：{name}")
        log_box.markdown(
            '<div class="timeline">' + "".join(f"<div>{line}</div>" for line in messages) + "</div>",
            unsafe_allow_html=True,
        )
        state.update(fn(state))
        completed = index
        progress.progress(completed / total, text=f"{name} 完成 ({completed}/{total})")
    report_path = write_full_report(state)
    researcher_path = write_researcher_insight_report(state, OUT)
    messages.append(f"{datetime.now().strftime('%H:%M:%S')} 已保存研究员洞察报告：{researcher_path.name}")
    log_box.markdown(
        '<div class="timeline">' + "".join(f"<div>{line}</div>" for line in messages) + "</div>",
        unsafe_allow_html=True,
    )
    return report_path


def render_amount_table(amount: float) -> None:
    rows = build_config_book_allocation(amount)
    st.dataframe(
        [
            {
                "品类": row["asset"],
                "细分": row["bucket"],
                "目标仓位": f'{row["weight"]}%',
                "金额": f'{row["amount"]} 亿',
                "久期/期限": row["duration"],
                "操作方向": row["action"],
            }
            for row in rows
        ],
        use_container_width=True,
        hide_index=True,
    )


st.set_page_config(page_title="债券投资交易助手", page_icon="📈", layout="wide")

st.markdown(
    """
    <style>
      .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1360px;
      }
      [data-testid="stSidebar"] {
        background: #0f1f1c;
      }
      [data-testid="stSidebar"] * {
        color: #eef7f3;
      }
      [data-testid="stSidebar"] .stButton > button {
        background: #2fb27c;
        color: #071410;
        border: 0;
        height: 44px;
        font-weight: 700;
      }
      .hero {
        padding: 22px 26px;
        background: linear-gradient(135deg, #10231f 0%, #1b3933 48%, #f5f7f4 48%, #f5f7f4 100%);
        border: 1px solid #dbe5df;
        border-radius: 10px;
        margin-bottom: 18px;
      }
      .hero h1 {
        margin: 0;
        color: #f4fbf8;
        font-size: 30px;
        letter-spacing: 0;
      }
      .hero p {
        margin: 8px 0 0;
        color: #cfe1da;
        font-size: 14px;
      }
      .hero .badge {
        display: inline-block;
        margin-bottom: 12px;
        padding: 4px 10px;
        border: 1px solid rgba(255,255,255,.28);
        border-radius: 999px;
        color: #dff7ed;
        font-size: 12px;
      }
      .section-card {
        border: 1px solid #dce5df;
        background: #ffffff;
        border-radius: 10px;
        padding: 18px;
        box-shadow: 0 6px 20px rgba(20, 41, 35, 0.06);
        margin-bottom: 16px;
      }
      .section-card h3 {
        margin: 0 0 6px;
        color: #17231f;
        font-size: 18px;
      }
      .section-card p {
        margin: 0;
        color: #65736d;
        font-size: 13px;
      }
      .metric-card {
        border: 1px solid #dce5df;
        background: #fbfcfb;
        border-radius: 10px;
        padding: 16px;
      }
      .metric-label {
        color: #6a7772;
        font-size: 13px;
      }
      .metric-value {
        margin-top: 6px;
        color: #11231d;
        font-size: 28px;
        font-weight: 800;
      }
      .metric-note {
        color: #81908a;
        font-size: 12px;
        margin-top: 4px;
      }
      .timeline {
        border-left: 2px solid #dfe8e3;
        padding-left: 14px;
        margin-top: 6px;
      }
      .timeline div {
        margin: 7px 0;
        color: #34443e;
        font-size: 13px;
      }
      .report-shell {
        border: 1px solid #dce5df;
        border-radius: 10px;
        background: #fff;
        padding: 8px 18px 18px;
      }
      div[data-testid="stDataFrame"] {
        border: 1px solid #dce5df;
        border-radius: 10px;
        overflow: hidden;
      }
      .stRadio [role="radiogroup"] {
        gap: 8px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <span class="badge">HTSC Bond Allocation Desk</span>
      <h1>债券投资交易助手</h1>
      <p>自有资金配置盘 · 五因素分析师 · 多空研究员辩论 · 配置盘交易员</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### 分析参数")
    amount = st.number_input("新增资金规模（亿元）", min_value=1.0, max_value=500.0, value=30.0, step=1.0)
    mode = st.radio(
        "运行模式",
        ["快速模式：宏观规则报告 + 真实LLM交易员", "完整模式：全Agent真实LLM"],
        help="完整模式会调用多个 LLM Agent，耗时明显更长。",
    )
    st.markdown("---")
    run_button = st.button("运行投资分析", type="primary", use_container_width=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">新增资金</div><div class="metric-value">{amount:.1f} 亿</div><div class="metric-note">本次配置规模</div></div>',
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">货基底线</div><div class="metric-value">≥10%</div><div class="metric-note">当前建议 15%</div></div>',
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">默认策略</div><div class="metric-value" style="font-size:22px;">流动性分层</div><div class="metric-note">叠加子弹型久期结构</div></div>',
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="section-card"><h3>输入资金的静态配置测算</h3><p>按当前配置盘交易员默认框架折算金额，真实运行后会由 LLM 根据市场状态修正。</p></div>',
    unsafe_allow_html=True,
)
render_amount_table(amount)

if run_button:
    OUT.mkdir(exist_ok=True)
    st.markdown(
        '<div class="section-card"><h3>实时运行进度</h3><p>每完成一个 Agent 或阶段都会刷新，避免黑箱等待。</p></div>',
        unsafe_allow_html=True,
    )
    progress = st.progress(0, text="准备运行")
    log_box = st.empty()
    report_path: Path | None = None
    try:
        started = time.time()
        if mode.startswith("快速模式"):
            steps = [
                "生成五因素宏观规则报告",
                "调用真实 LLM 配置盘交易员",
                "保存最终投资策略报告",
            ]
            logs = []
            for i, step in enumerate(steps, start=1):
                logs.append(f"{datetime.now().strftime('%H:%M:%S')} {step}")
                log_box.markdown(
                    '<div class="timeline">' + "".join(f"<div>{line}</div>" for line in logs) + "</div>",
                    unsafe_allow_html=True,
                )
                progress.progress((i - 1) / len(steps), text=step)
                if i == 1:
                    generate_macro_analyst_report()
                elif i == 2:
                    report_path = run_fast_trader(amount)
                progress.progress(i / len(steps), text=f"{step} 完成")
        else:
            report_path = run_full_pipeline(amount, progress, log_box)

        elapsed = time.time() - started
        st.success(f"分析完成，用时 {elapsed:.1f} 秒")
        if report_path and report_path.exists():
            content = report_path.read_text(encoding="utf-8", errors="replace")
            st.markdown(
                '<div class="section-card"><h3>最终配置盘投资策略报告</h3><p>可直接用于审批前讨论，仍需投资经理、交易员和风控复核。</p></div>',
                unsafe_allow_html=True,
            )
            st.markdown('<div class="report-shell">', unsafe_allow_html=True)
            st.markdown(content)
            st.markdown("</div>", unsafe_allow_html=True)
            st.download_button(
                "下载 Markdown 报告",
                data=content,
                file_name=report_path.name,
                mime="text/markdown",
                use_container_width=True,
            )
    except Exception as exc:
        st.error(f"运行失败：{exc}")
        st.info("请检查 .env 中的 DeepSeek API Key、模型名和网络连接。")
else:
    latest = sorted(OUT.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True) if OUT.exists() else []
    if latest:
        with st.expander("查看最近一份报告"):
            st.markdown('<div class="report-shell">', unsafe_allow_html=True)
            st.markdown(latest[0].read_text(encoding="utf-8", errors="replace"))
            st.markdown("</div>", unsafe_allow_html=True)
