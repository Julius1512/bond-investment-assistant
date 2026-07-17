const fs = require("fs");
const path = require("path");
const { call } = require("C:/Users/CJH/.agents/skills/ifind-finance-data/call-node.js");

const ROOT = process.cwd();
const OUT = path.join(ROOT, "全部数据", "数据", "00_全量数据汇总");
fs.mkdirSync(OUT, { recursive: true });

const jobs = [
  {
    name: "ifind_gap_ncd_aaa_curve_20260701_20260716",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "中债商业银行同业存单到期收益率(AAA):1个月、3个月、6个月、1年，2026-07-01至2026-07-16",
    },
  },
  {
    name: "ifind_gap_ncd_aaa_issue_rate_20260701_20260716",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "同业存单发行利率(AAA):1个月、3个月、6个月、1年，2026-07-01至2026-07-16",
    },
  },
  {
    name: "ifind_gap_irs_fr007_curve_20260716",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "利率互换收盘曲线 FR007 1年、2年、3年、5年、10年，2026-07-16",
    },
  },
  {
    name: "ifind_gap_omo_mlf_maturity_20260716_20260815",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "公开市场操作 逆回购投放 逆回购到期 公开市场净投放 MLF投放 MLF到期，2026-07-16至2026-08-15，每日",
    },
  },
  {
    name: "ifind_gap_gov_bond_calendar_20260716_20260815",
    server: "bond",
    tool: "bond_basic_info",
    params: {
      query: "2026-07-16至2026-08-15 国债、地方政府债、政策性金融债发行计划，发行日、缴款日、发行规模、期限、债券简称、债券代码",
    },
  },
  {
    name: "ifind_gap_gov_bond_net_financing_20260716_20260815",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "国债、地方政府债、政策性金融债发行量、到期偿还量、净融资，2026-07-16至2026-08-15，周度",
    },
  },
  {
    name: "ifind_gap_futures_ctd_irr_basis_20260716",
    server: "bond",
    tool: "bond_market_data",
    params: {
      query: "国债期货 T2609、TF2609、TL2609 在2026-07-16的CTD券、转换因子、IRR、基差、净基差、收盘价、持仓量",
    },
  },
  {
    name: "ifind_gap_money_fund_perf_20260716",
    server: "fund",
    tool: "get_fund_market_performance",
    params: {
      query: "华宝添益、银华日利、建信添益、国泰货币、南方现金增利货币A在2026-07-16的七日年化收益率、万份收益、基金规模",
    },
  },
  {
    name: "ifind_gap_macro_activity_detail_202606",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "中国固定资产投资完成额累计同比、社会消费品零售总额当月同比、出口金额当月同比、进口金额当月同比，2026-06",
    },
  },
  {
    name: "ifind_gap_credit_structure_202606",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "社会融资规模增量:票据融资:当月值，金融机构新增人民币贷款:居民户中长期贷款:当月值，金融机构新增人民币贷款:企事业单位中长期贷款:当月值，2026-06",
    },
  },
  {
    name: "ifind_gap_fiscal_fund_income_202606",
    server: "edb",
    tool: "get_edb_data",
    params: {
      query: "全国政府性基金收入累计同比、全国政府性基金支出累计同比、一般公共预算收入累计同比、一般公共预算支出累计同比，2026-06",
    },
  },
];

function save(name, payload) {
  fs.writeFileSync(path.join(OUT, `${name}.json`), JSON.stringify(payload, null, 2), "utf8");
}

async function runJob(job) {
  try {
    const result = await call(job.server, job.tool, job.params);
    save(job.name, { request: job, result });
    console.log(`${job.name}: saved`);
  } catch (error) {
    save(`${job.name}_ERROR`, {
      request: job,
      error: String(error),
      stack: error && error.stack,
    });
    console.error(`${job.name}: error ${error}`);
  }
  await new Promise((resolve) => setTimeout(resolve, 1000));
}

async function main() {
  for (const job of jobs) {
    await runJob(job);
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
