const fs = require("fs");
const path = require("path");
const { call } = require("C:/Users/CJH/.agents/skills/ifind-finance-data/call-node.js");

const ROOT = "C:/1111-new start/华泰债券投资交易助手";
const OUT = path.join(ROOT, "全部数据", "数据", "00_全量数据汇总");
fs.mkdirSync(OUT, { recursive: true });

async function run(name, tool, params) {
  try {
    const result = await call("fund", tool, params);
    fs.writeFileSync(path.join(OUT, `${name}.json`), JSON.stringify({ request: { name, tool, params }, result }, null, 2), "utf8");
    console.log(`${name}: saved`);
  } catch (error) {
    fs.writeFileSync(path.join(OUT, `${name}_ERROR.json`), JSON.stringify({ request: { name, tool, params }, error: String(error) }, null, 2), "utf8");
    console.error(`${name}: error ${error}`);
  }
}

async function main() {
  await run("ifind_money_fund_search_20260716_v2", "search_funds", {
    query: "货币基金 7日年化收益率 万份收益 规模 场内货币基金 场外货币基金 2026-07-16",
  });
  await new Promise((resolve) => setTimeout(resolve, 800));
  await run("ifind_money_fund_performance_20260716", "get_fund_market_performance", {
    query: "华宝添益 银华日利 建信添益 国泰货币 南方现金增利 2026-07-16 7日年化收益率 万份收益 规模",
  });
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
