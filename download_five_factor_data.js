const fs = require("fs");
const path = require("path");
const { call } = require("C:/Users/CJH/.agents/skills/ifind-finance-data/call-node.js");

const ROOT = "C:/1111-new start/华泰债券投资交易助手";
const ALL = path.join(ROOT, "全部数据", "数据", "00_全量数据汇总");
fs.mkdirSync(ALL, { recursive: true });

function saveJson(name, payload) {
  fs.writeFileSync(path.join(ALL, `${name}.json`), JSON.stringify(payload, null, 2), "utf8");
}

async function runOne(job) {
  try {
    const result = await call(job.server, job.tool, job.params);
    saveJson(job.name, { request: job, result });
    console.log(`${job.name}: saved`);
  } catch (error) {
    saveJson(`${job.name}_ERROR`, {
      request: job,
      error: String(error),
      stack: error && error.stack,
    });
    console.error(`${job.name}: error ${error}`);
  }
  await new Promise((resolve) => setTimeout(resolve, 750));
}

async function main() {
  const jobs = [
    {
      name: "ifind_funding_cost_curve_20260701_20260716",
      server: "edb",
      tool: "get_edb_data",
      params: {
        query: "DR007 R007 GC001 GC007 同业存单 AAA 1个月 3个月 6个月 1年 到期收益率 2026-07-01至2026-07-16",
      },
    },
    {
      name: "ifind_repo_maturity_omo_20260701_20260815",
      server: "edb",
      tool: "get_edb_data",
      params: {
        query: "央行公开市场操作 逆回购投放 逆回购到期 净投放 MLF到期 MLF投放 2026-07-01至2026-08-15",
      },
    },
    {
      name: "ifind_market_sentiment_dashboard_20260701_20260716",
      server: "bond",
      tool: "bond_market_data",
      params: {
        query: "利率债 二级成交量 买卖价差 估值偏离 基金久期 国债 地方债 2026-07-01至2026-07-16",
      },
    },
    {
      name: "ifind_bond_market_sentiment_news_20260701_20260716",
      server: "news",
      tool: "search_news",
      params: {
        query: "债市情绪 基金久期 杠杆 买卖价差 估值偏离 利率债成交 国债期货",
        time_start: "2026-07-01",
        time_end: "2026-07-16",
        size: 15,
      },
    },
    {
      name: "ifind_supply_calendar_20260716_20260815",
      server: "edb",
      tool: "get_edb_data",
      params: {
        query: "国债 地方政府债 政策性金融债 发行日历 缴款日 到期偿还 净融资 2026-07-16至2026-08-15",
      },
    },
    {
      name: "ifind_policy_window_20260701_20260716",
      server: "news",
      tool: "search_news",
      params: {
        query: "央行公开市场 MLF LPR 财政发债节奏 地方债发行 监管窗口指导 债券投资交易 内控指引",
        time_start: "2026-07-01",
        time_end: "2026-07-16",
        size: 15,
      },
    },
    {
      name: "ifind_macro_fundamental_series_202401_202606",
      server: "edb",
      tool: "get_edb_data",
      params: {
        query: "中国 GDP CPI PPI 社会融资规模 PMI 房地产开发投资 商品房销售面积 财政收入 财政支出 2024-01至2026-06 月度 季度",
      },
    },
  ];

  for (const job of jobs) {
    await runOne(job);
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
