const REQUIRED = ["order_id", "order_date", "region", "category", "net_sales", "cost", "units"];
const $ = (id) => document.getElementById(id);
let allRows = [];
let currentFile = "synthetic sample";
let evidencePrompt = "";

function parseCSV(text) {
  const source = text.replace(/^\uFEFF/, "");
  if (!source.trim()) return [];
  const records = []; let row = []; let value = ""; let quoted = false;
  for (let i = 0; i < source.length; i++) {
    const char = source[i];
    if (char === '"' && quoted && source[i + 1] === '"') { value += '"'; i++; }
    else if (char === '"' && quoted) quoted = false;
    else if (char === '"' && !quoted && value === "") quoted = true;
    else if (char === "," && !quoted) { row.push(value); value = ""; }
    else if ((char === "\n" || char === "\r") && !quoted) {
      row.push(value); value = "";
      if (row.some((cell) => cell.trim() !== "")) records.push(row);
      row = [];
      if (char === "\r" && source[i + 1] === "\n") i++;
    } else value += char;
  }
  if (quoted) throw new Error("The CSV has an unclosed quoted field.");
  row.push(value); if (row.some((cell) => cell.trim() !== "")) records.push(row);
  if (!records.length) return [];
  const headers = records[0].map((h) => h.trim().toLowerCase());
  if (new Set(headers).size !== headers.length) throw new Error("CSV column names must be unique after trimming and case normalization.");
  const absent = REQUIRED.filter((key) => !headers.includes(key));
  if (absent.length) throw new Error(`Required columns not found: ${absent.join(", ")}. Expected: ${REQUIRED.join(", ")}.`);
  return records.slice(1).map((cells, index) => {
    if (cells.length !== headers.length) throw new Error(`Malformed CSV record ${index + 2}: expected ${headers.length} columns but found ${cells.length}.`);
    const row = {};
    headers.forEach((header, index) => { row[header] = (cells[index] ?? "").trim(); });
    return row;
  });
}

function assess(rows) {
  const ids = new Map();
  for (const row of rows) ids.set(row.order_id, (ids.get(row.order_id) || 0) + 1);
  const errors = { duplicate: 0, missing: 0, invalidDate: 0, invalidValues: 0 };
  const valid = [];
  for (const row of rows) {
    let ok = true;
    if (!row.order_id || !row.order_date || !row.region || !row.category) { errors.missing++; ok = false; }
    if (ids.get(row.order_id) > 1) { errors.duplicate++; ok = false; }
    const date = new Date(`${row.order_date}T00:00:00Z`);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(row.order_date) || Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== row.order_date) { errors.invalidDate++; ok = false; }
    const rawNumbers = [row.net_sales, row.cost, row.units];
    const numbers = rawNumbers.map((value) => value.trim() === "" ? Number.NaN : Number(value));
    const [net, cost, units] = numbers;
    if (!Number.isFinite(net) || !Number.isFinite(cost) || !Number.isFinite(units) || net < 0 || cost < 0 || units <= 0) { errors.invalidValues++; ok = false; }
    if (ok) valid.push({ ...row, order_date: date, net_sales: net, cost, units });
  }
  return { valid, errors, flagged: rows.length - valid.length };
}

function sum(rows, key) { return rows.reduce((total, row) => total + row[key], 0); }
function money(value) { return new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(value); }
function percent(value) { return `${(value * 100).toFixed(1)}%`; }

function filteredRows() {
  const { valid } = assess(allRows);
  const category = $("category-filter").value; const region = $("region-filter").value;
  return valid.filter((row) => (category === "all" || row.category === category) && (region === "all" || row.region === region));
}

function buildMonthSummary(rows) {
  const map = new Map();
  for (const row of rows) {
    const key = row.order_date.toISOString().slice(0, 7);
    if (!map.has(key)) map.set(key, { month: key, sales: 0, profit: 0 });
    const item = map.get(key); item.sales += row.net_sales; item.profit += row.net_sales - row.cost;
  }
  return [...map.values()].sort((a,b) => a.month.localeCompare(b.month));
}

function renderChart(months) {
  const canvas = $("trend-chart"); const ctx = canvas.getContext("2d");
  const ratio = window.devicePixelRatio || 1; const width = canvas.clientWidth || 800; const height = 275;
  canvas.width = Math.round(width * ratio); canvas.height = Math.round(height * ratio); canvas.style.height = `${height}px`;
  ctx.scale(ratio, ratio); ctx.clearRect(0, 0, width, height);
  if (!months.length) { ctx.fillStyle = "#758685"; ctx.font = "12px Arial"; ctx.fillText("No valid records for this filter.", 20, 40); return; }
  const left = 42, top = 18, right = width - 12, bottom = height - 30;
  const max = Math.max(...months.map((item) => Math.max(item.sales, item.profit)), 1) * 1.08;
  ctx.strokeStyle = "#e7eeea"; ctx.fillStyle = "#829391"; ctx.font = "9px Arial"; ctx.textAlign = "right";
  for (let i = 0; i <= 4; i++) {
    const y = top + ((bottom - top) * i) / 4; const label = money(max * (1 - i / 4));
    ctx.beginPath(); ctx.moveTo(left, y); ctx.lineTo(right, y); ctx.stroke(); ctx.fillText(label, left - 8, y + 3);
  }
  const series = [{ key: "sales", color: "#0e8b72" }, { key: "profit", color: "#df7d5d" }];
  for (const item of series) {
    ctx.beginPath(); ctx.strokeStyle = item.color; ctx.lineWidth = 2.5;
    months.forEach((point, index) => {
      const x = left + (months.length === 1 ? 0 : (right - left) * index / (months.length - 1));
      const y = bottom - (bottom - top) * point[item.key] / max;
      if (index === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
  }
  const step = Math.max(1, Math.ceil(months.length / 6)); ctx.textAlign = "center";
  months.forEach((item, index) => {
    if (index % step !== 0 && index !== months.length - 1) return;
    const x = left + (months.length === 1 ? 0 : (right - left) * index / (months.length - 1));
    ctx.fillStyle = "#81918e"; ctx.fillText(new Date(`${item.month}-01T00:00:00Z`).toLocaleString("en-US", { month: "short", timeZone: "UTC" }), x, height - 8);
  });
}

function render() {
  const { valid } = assess(allRows); const rows = filteredRows(); const net = sum(rows, "net_sales");
  const cost = sum(rows, "cost"); const profit = net - cost; const margin = net ? profit / net : 0;
  $("metric-orders").textContent = money(rows.length);
  $("metric-sales").textContent = money(net);
  $("metric-profit").textContent = money(profit);
  $("metric-margin").textContent = net ? percent(margin) : "n.a.";
  const q = assess(allRows); $("qa-count").textContent = `${q.flagged} flagged`;
  const issueLabels = [["duplicate", "Duplicate order IDs"], ["missing", "Missing required fields"], ["invalidDate", "Invalid dates"], ["invalidValues", "Invalid sales, cost, or units"]];
  $("issue-list").innerHTML = issueLabels.map(([key,label]) => `<li><span>${label}</span><b>${q.errors[key]}</b></li>`).join("");
  $("population-note").textContent = `${valid.length} of ${allRows.length} rows are eligible overall. Current filter: ${rows.length} valid rows. Flagged rows are excluded from every KPI.`;
  const segmentMap = new Map();
  for (const row of rows) {
    if (!segmentMap.has(row.category)) segmentMap.set(row.category, []);
    segmentMap.get(row.category).push(row);
  }
  const segments = [...segmentMap.entries()].map(([name, group]) => ({ name, orders: group.length, sales: sum(group,"net_sales"), margin: (sum(group,"net_sales") - sum(group,"cost")) / Math.max(sum(group,"net_sales"), 1) })).sort((a,b) => b.sales-a.sales);
  $("category-rows").innerHTML = segments.length ? segments.map((item) => `<tr><td>${escapeHtml(item.name)}</td><td>${item.orders}</td><td>${money(item.sales)}</td><td>${percent(item.margin)}</td></tr>`).join("") : '<tr><td colspan="4">No valid records for this filter.</td></tr>';
  renderChart(buildMonthSummary(rows));
  $("status-line").textContent = `${currentFile} · ${rows.length} eligible records in this view · calculations refresh in your browser.`;
  evidencePrompt = ""; $("copy-brief").disabled = true;
}

function escapeHtml(text) { return String(text).replace(/[&<>"']/g, (char) => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[char])); }

function setFilterOptions() {
  for (const [id,key] of [["category-filter","category"],["region-filter","region"]]) {
    const select = $(id); const existing = select.value;
    const values = [...new Set(allRows.map((row) => row[key]).filter(Boolean))].sort();
    select.innerHTML = `<option value="all">All ${key === "category" ? "categories" : "regions"}</option>` + values.map((value) => `<option value="${escapeHtml(value)}">${escapeHtml(value)}</option>`).join("");
    if (values.includes(existing)) select.value = existing;
  }
}

function evidencePacket() {
  const rows = filteredRows(); const net = sum(rows,"net_sales"); const cost = sum(rows,"cost"); const profit = net - cost;
  const segments = new Map(); for (const row of rows) { if (!segments.has(row.category)) segments.set(row.category,[]); segments.get(row.category).push(row); }
  const categories = [...segments.entries()].map(([name,group]) => ({category:name, orders:group.length, net_sales:Number(sum(group,"net_sales").toFixed(2)), gross_margin:Number(((sum(group,"net_sales")-sum(group,"cost"))/Math.max(sum(group,"net_sales"),1)).toFixed(4))})).sort((a,b)=>b.net_sales-a.net_sales);
  const packet = { population:{valid_rows:rows.length, filters:{category:$("category-filter").value,region:$("region-filter").value}}, facts:[
    {id:"M01",metric:"valid_orders",value:rows.length,definition:"quality-cleared row count"},
    {id:"M02",metric:"net_sales",value:Number(net.toFixed(2)),definition:"sum of eligible net_sales"},
    {id:"M03",metric:"gross_profit",value:Number(profit.toFixed(2)),definition:"eligible net_sales less cost"},
    {id:"M04",metric:"gross_margin",value:Number((net?profit/net:0).toFixed(4)),definition:"gross_profit divided by net_sales"}
  ], category_summary:categories, data_quality:{flagged_rows:assess(allRows).flagged,excluded_from_metrics:true} };
  const prompt = `You are an analyst assistant. Interpret only the supplied evidence packet. Do not invent benchmarks, causes, forecasts, or metrics. Every insight must cite one or more supplied evidence IDs. Do not put digits or numeric claims in generated prose; the application will display computed values separately. Separate observed pattern, possible explanation, and recommended validation. If evidence is insufficient, say so. Return JSON with keys summary, insights, content_assets, caveats. Each insight must have claim, evidence_ids, possible_explanation, next_check. Include two content_assets: one stakeholder-ready summary and one short faceless-video voiceover script; each needs format, text, evidence_ids, and must use only evidence-backed language.\n\nEVIDENCE PACKET (aggregates only; no row-level or customer data):\n${JSON.stringify(packet,null,2)}`;
  return { packet, prompt };
}

async function loadText(text, name) {
  try {
    const rows = parseCSV(text);
    if (!rows.length) throw new Error("The CSV contains no data rows.");
    allRows = rows; currentFile = name; setFilterOptions(); render();
  } catch (error) { $("status-line").textContent = error.message; }
}

$("category-filter").addEventListener("change", render);
$("region-filter").addEventListener("change", render);
$("file-input").addEventListener("change", async (event) => {
  const file = event.target.files?.[0]; if (!file) return;
  await loadText(await file.text(), `Local file · ${file.name}`);
});
$("reset-button").addEventListener("click", async () => {
  $("file-input").value = ""; $("category-filter").value = "all"; $("region-filter").value = "all";
  await fetch("sample_data.csv", { cache: "no-store" }).then((response) => { if (!response.ok) throw new Error("Sample data could not be loaded."); return response.text(); }).then((text) => loadText(text,"synthetic sample"));
});
$("build-brief").addEventListener("click", () => {
  const {packet,prompt} = evidencePacket(); evidencePrompt = prompt;
  $("packet-box").textContent = `Prepared ${packet.facts.length} evidence facts across ${packet.population.valid_rows} eligible rows.\n\n${prompt}`;
  $("copy-brief").disabled = false;
});
$("copy-brief").addEventListener("click", async () => {
  if (!evidencePrompt) return;
  await navigator.clipboard.writeText(evidencePrompt);
  $("copy-brief").textContent = "Copied"; window.setTimeout(() => { $("copy-brief").textContent = "Copy prompt"; }, 1600);
});
window.addEventListener("resize", () => { if (allRows.length) render(); });

fetch("sample_data.csv", { cache: "no-store" })
  .then((response) => { if (!response.ok) throw new Error("Could not load the sample CSV. Open this page from the portfolio site or use a local web server."); return response.text(); })
  .then((text) => loadText(text,"synthetic sample"))
  .catch((error) => { $("status-line").textContent = error.message; });


