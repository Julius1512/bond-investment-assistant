const fs = require("fs");
const path = require("path");
const { call } = require("C:/Users/CJH/.agents/skills/ifind-finance-data/call-node.js");

const ROOT = "C:/1111-new start/华泰债券投资交易助手";
const OUT = path.join(ROOT, "全部数据", "数据", "00_全量数据汇总");
fs.mkdirSync(OUT, { recursive: true });

function save(name, payload) {
  fs.writeFileSync(path.join(OUT, `${name}.json`), JSON.stringify(payload, null, 2), "utf8");
}

async function run(job) {
  try {
    const result = await call(job.server, job.tool, job.params);
    save(job.name, { request: job, result });
    console.log(`${job.name}: saved`);
  } catch (error) {
    save(`${job.name}_ERROR`, { request: job, error: String(error), stack: error && error.stack });
    console.error(`${job.name}: error ${error}`);
  }
  await new Promise((resolve) => setTimeout(resolve, 800));
}

async function main() {
  const jobs = [
    // 先搜索宏观指标口径
    { name: "search_edb_gdp_quarterly", server: "edb", tool: "search_edb", params: { query: "中国 GDP 季度 同比 2026 二季度" } },
    { name: "search_edb_cpi_ppi_monthly", server: "edb", tool: "search_edb", params: { query: "中国 CPI PPI 月度 同比 2026年6月" } },
    { name: "search_edb_social_financing_credit", server: "edb", tool: "search_edb", params: { query: "社会融资规模 当月值 新增人民币贷款 票据融资 2026年6月" } },
    { name: "search_edb_fiscal_revenue_fund", server: "edb", tool: "search_edb", params: { query: "公共财政收入 政府性基金收入 月度 累计 2026年6月" } },
    { name: "search_edb_pmi_components", server: "edb", tool: "search_edb", params: { query: "制造业PMI 新订单 新出口订单 出厂价格 购进价格 非制造业PMI 2026年6月" } },
    { name: "search_edb_highfreq_macro", server: "edb", tool: "search_edb", params: { query: "30大中城市 商品房 成交面积 高炉开工率 PTA开工率 南华工业品指数 日度 周度" } },
    { name: "search_edb_ncd_repo_gc", server: "edb", tool: "search_edb", params: { query: "GC001 GC007 DR007 R007 同业存单 AAA 发行利率 到期收益率" } },
    { name: "search_edb_bond_supply_calendar", server: "edb", tool: "search_edb", params: { query: "国债 地方政府债 政策性金融债 发行计划 缴款日 净融资 周度" } },

    // 直接取宏观与高频数据
    { name: "ifind_macro_2026q2_202606_core", server: "edb", tool: "get_edb_data", params: { query: "GDP:不变价:当季同比 CPI:当月同比 PPI:全部工业品:当月同比 2026Q2 2026-06" } },
    { name: "ifind_social_financing_credit_202606", server: "edb", tool: "get_edb_data", params: { query: "社会融资规模:当月值 新增人民币贷款:当月值 票据融资:当月值 企业债券融资:当月值 政府债券融资:当月值 2026-06" } },
    { name: "ifind_fiscal_202606", server: "edb", tool: "get_edb_data", params: { query: "公共财政收入:累计同比 公共财政支出:累计同比 政府性基金收入:累计同比 政府性基金支出:累计同比 2026-06" } },
    { name: "ifind_pmi_components_202606", server: "edb", tool: "get_edb_data", params: { query: "制造业PMI 非制造业PMI 制造业PMI:新订单 制造业PMI:新出口订单 制造业PMI:出厂价格 制造业PMI:主要原材料购进价格 2026-06" } },
    { name: "ifind_macro_activity_202606", server: "edb", tool: "get_edb_data", params: { query: "工业增加值:当月同比 固定资产投资完成额:累计同比 房地产开发投资完成额:累计同比 商品房销售面积:累计同比 进出口金额:当月同比 2026-06" } },
    { name: "ifind_highfreq_macro_20260701_20260716", server: "edb", tool: "get_edb_data", params: { query: "30大中城市商品房成交面积 高炉开工率 PTA产业链负荷率 南华工业品指数 2026-07-01至2026-07-16" } },

    // 资金成本曲线与公开市场到期
    { name: "ifind_repo_dr_r_gc_20260701_20260716", server: "edb", tool: "get_edb_data", params: { query: "DR001 DR007 R001 R007 GC001 GC007 2026-07-01至2026-07-16" } },
    { name: "ifind_ncd_aaa_curve_20260701_20260716", server: "edb", tool: "get_edb_data", params: { query: "同业存单 AAA 1个月 3个月 6个月 1年 到期收益率 发行利率 2026-07-01至2026-07-16" } },
    { name: "ifind_omo_mlf_maturity_20260716_20260815", server: "edb", tool: "get_edb_data", params: { query: "逆回购到期 逆回购投放 公开市场净投放 MLF到期 MLF投放 2026-07-16至2026-08-15" } },
    { name: "ifind_irs_fr007_curve_20260716", server: "edb", tool: "get_edb_data", params: { query: "FR007利率互换 1年 2年 5年 10年 IRS Swap Spread 2026-07-16" } },

    // 供给日历
    { name: "ifind_treasury_local_policybank_supply_20260716_20260815", server: "bond", tool: "bond_market_data", params: { query: "2026-07-16至2026-08-15 国债 地方政府债 政策性金融债 发行计划 缴款日 发行规模 到期偿还 净融资" } },
    { name: "ifind_supply_news_calendar_20260716_20260815", server: "news", tool: "search_news", params: { query: "未来四周 国债发行 地方债发行 政金债发行 缴款日 发行计划 净融资", time_start: "2026-07-16", time_end: "2026-08-15", size: 15 } },

    // 货基收益率与筛选
    { name: "ifind_money_fund_yield_20260716", server: "fund", tool: "fund_data", params: { query: "场内货币基金 场外货币基金 7日年化收益率 万份收益 2026-07-16 规模 流动性" } },
    { name: "ifind_money_fund_search_20260716", server: "fund", tool: "fund_search", params: { query: "货币基金 7日年化收益率 规模 场内 场外 2026-07-16" } },

    // 二级交易、活跃券、基差
    { name: "ifind_active_treasury_260010_20260701_20260716", server: "bond", tool: "bond_market_data", params: { query: "26附息国债10 2026-07-01至2026-07-16 成交收益率 成交量 净价 买卖价差 估值偏离 久期" } },
    { name: "ifind_futures_basis_ctd_irr_20260716", server: "bond", tool: "bond_market_data", params: { query: "国债期货 T2609 TF2609 TL2609 CTD券 转换因子 基差 净基差 IRR 2026-07-16" } },
  ];

  for (const job of jobs) await run(job);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
