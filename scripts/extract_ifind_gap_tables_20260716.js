const fs = require("fs");
const path = require("path");

const ROOT = process.cwd();
const IN = path.join(ROOT, "全部数据", "数据", "00_全量数据汇总");
const OUT = path.join(ROOT, "derived_data");
fs.mkdirSync(OUT, { recursive: true });

const targets = [
  "ifind_gap_ncd_aaa_curve_20260701_20260716",
  "ifind_gap_irs_fr007_curve_20260716",
  "ifind_gap_macro_activity_detail_202606",
  "ifind_gap_fiscal_fund_income_202606",
  "ifind_gap_credit_structure_202606",
];

function collectTables(value, tables = []) {
  if (Array.isArray(value)) {
    for (const item of value) collectTables(item, tables);
    return tables;
  }
  if (value && typeof value === "object") {
    if (value.is_standard_table && Array.isArray(value.columns) && Array.isArray(value.data)) {
      tables.push(value);
    }
    for (const item of Object.values(value)) collectTables(item, tables);
    return tables;
  }
  if (typeof value === "string" && value.trim().startsWith("{")) {
    try {
      collectTables(JSON.parse(value), tables);
    } catch {
      // Ignore natural-language strings.
    }
  }
  return tables;
}

function csvEscape(value) {
  const text = value == null ? "" : String(value);
  if (/[",\n\r]/.test(text)) return `"${text.replace(/"/g, '""')}"`;
  return text;
}

for (const name of targets) {
  const file = path.join(IN, `${name}.json`);
  if (!fs.existsSync(file)) continue;
  const payload = JSON.parse(fs.readFileSync(file, "utf8"));
  const tables = collectTables(payload);
  if (!tables.length) {
    console.log(`${name}: no standard table`);
    continue;
  }
  const table = tables[0];
  const rows = [table.columns, ...table.data];
  const csv = rows.map((row) => row.map(csvEscape).join(",")).join("\n");
  const out = path.join(OUT, `${name}.csv`);
  fs.writeFileSync(out, csv, "utf8");
  console.log(`${name}: wrote ${table.data.length} rows`);
}
