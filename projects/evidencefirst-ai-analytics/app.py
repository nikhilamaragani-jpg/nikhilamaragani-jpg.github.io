"""EvidenceFirst: local-first KPI and optional local-LLM narrative CLI."""
import argparse
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.error import URLError, HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

REQUIRED = ("order_id", "order_date", "region", "category", "net_sales", "cost", "units")


def load_rows(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        raw_headers = reader.fieldnames or []
        normalized = [str(header or "").strip().lower() for header in raw_headers]
        if len(normalized) != len(set(normalized)):
            raise ValueError("CSV column names must be unique after trimming and case normalization.")
        headers = set(normalized)
        missing = sorted(set(REQUIRED) - headers)
        if missing:
            raise ValueError("Missing required CSV columns: " + ", ".join(missing))
        rows = []
        for row in reader:
            if None in row:
                raise ValueError(f"Malformed CSV row near line {reader.line_num}: more values than header columns.")
            rows.append({str(k).strip().lower(): (v or "").strip() for k,v in row.items()})
        return rows


def analyze(rows):
    counts = Counter(row.get("order_id", "") for row in rows if row.get("order_id", ""))
    issues = Counter()
    eligible = []
    for row in rows:
        valid = True
        if any(not row.get(key) for key in ("order_id","order_date","region","category")):
            issues["missing_required_fields"] += 1; valid = False
        if counts[row.get("order_id", "")] > 1:
            issues["duplicate_order_id"] += 1; valid = False
        try:
            date = datetime.strptime(row.get("order_date", ""), "%Y-%m-%d").date()
            if date.isoformat() != row.get("order_date", ""):
                raise ValueError("date must use YYYY-MM-DD")
        except ValueError:
            issues["invalid_date"] += 1; valid = False; date = None
        try:
            net = float(row.get("net_sales", "")); cost = float(row.get("cost", "")); units = float(row.get("units", ""))
            if not all(math.isfinite(value) for value in (net, cost, units)) or net < 0 or cost < 0 or units <= 0:
                raise ValueError("negative or zero business value")
        except (TypeError, ValueError):
            issues["invalid_sales_cost_or_units"] += 1; valid = False
        if valid:
            eligible.append({**row, "date": date, "net_sales_value": net, "cost_value": cost, "units_value": units})
    flagged = len(rows) - len(eligible)
    sales = sum(row["net_sales_value"] for row in eligible)
    cost = sum(row["cost_value"] for row in eligible)
    profit = sales - cost
    categories = defaultdict(list); months = defaultdict(list)
    for row in eligible:
        categories[row["category"]].append(row)
        months[row["date"].strftime("%Y-%m")].append(row)
    category_summary = []
    for name, group in sorted(categories.items(), key=lambda item: sum(r["net_sales_value"] for r in item[1]), reverse=True):
        segment_sales = sum(row["net_sales_value"] for row in group)
        segment_cost = sum(row["cost_value"] for row in group)
        category_summary.append({"category": name, "valid_orders": len(group), "net_sales": round(segment_sales,2), "gross_margin": round((segment_sales-segment_cost)/segment_sales,4) if segment_sales else None})
    monthly = []
    for month, group in sorted(months.items()):
        month_sales = sum(row["net_sales_value"] for row in group)
        month_cost = sum(row["cost_value"] for row in group)
        monthly.append({"month":month,"valid_orders":len(group),"net_sales":round(month_sales,2),"gross_profit":round(month_sales-month_cost,2)})
    metrics = {
        "M01": {"name":"valid_orders","value":len(eligible),"definition":"Count of unique quality-cleared synthetic order rows."},
        "M02": {"name":"net_sales","value":round(sales,2),"definition":"Sum of supplied net_sales for eligible rows."},
        "M03": {"name":"gross_profit","value":round(profit,2),"definition":"Eligible net_sales minus supplied cost."},
        "M04": {"name":"gross_margin","value":round(profit/sales,4) if sales else None,"definition":"Gross profit divided by net sales; unavailable when sales are zero."},
    }
    evidence = {**metrics,
        "S01": {"name":"top_category_by_net_sales","value":category_summary[0]["category"] if category_summary else None,"definition":"Category with highest eligible net sales in this file."},
        "S02": {"name":"category_summary","value":category_summary,"definition":"Valid order count, net sales and margin by category."},
        "T01": {"name":"monthly_summary","value":monthly,"definition":"Valid order count, net sales and gross profit by calendar month."},
    }
    return {"population":{"source_rows":len(rows),"valid_rows":len(eligible),"flagged_rows":flagged,"excluded_rows_from_metrics":flagged},"data_quality":{"issue_row_counts":dict(issues),"duplicate_policy":"Every row sharing a duplicate order_id is excluded.","invalid_rows_excluded":True},"metrics":metrics,"evidence":evidence,"category_summary":category_summary,"monthly_summary":monthly}


def validate_model_output(text, evidence):
    try:
        result = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"The local model did not return valid JSON: {exc}")
    if not isinstance(result, dict) or not isinstance(result.get("summary"), str) or not isinstance(result.get("insights"), list):
        raise ValueError("Expected JSON with a text summary and an insights list.")
    if not result["summary"].strip() or re.search(r"\d", result["summary"]):
        raise ValueError("The model summary is empty or contains a numeric assertion; keep numeric values in the calculated evidence only.")
    known_ids = set(evidence)
    accepted = []
    for item in result["insights"][:5]:
        if not isinstance(item, dict) or not isinstance(item.get("claim"), str):
            continue
        ids = item.get("evidence_ids", [])
        if not isinstance(ids, list) or not ids or any(identifier not in known_ids for identifier in ids):
            continue
        if re.search(r"\d", item["claim"]):
            continue  # Numeric assertions are displayed from Python's calculations, never model prose.
        explanation = str(item.get("possible_explanation", ""))
        next_check = str(item.get("next_check", ""))
        if re.search(r"\d", explanation) or re.search(r"\d", next_check):
            continue
        accepted.append({"claim":item["claim"].strip(),"evidence_ids":ids,"possible_explanation":explanation.strip(),"next_check":next_check.strip()})
    if not accepted:
        raise ValueError("No model insight passed evidence-ID and numeric-claim checks; review the raw response before using it.")
    assets = []
    for asset in result.get("content_assets", [])[:2]:
        if not isinstance(asset, dict) or not isinstance(asset.get("text"), str):
            continue
        ids = asset.get("evidence_ids", [])
        if not isinstance(ids, list) or not ids or any(identifier not in known_ids for identifier in ids):
            continue
        if re.search(r"\d", asset["text"]):
            continue
        assets.append({"format":str(asset.get("format", "content")).strip(),"text":asset["text"].strip(),"evidence_ids":ids})
    caveats = [str(item).strip() for item in result.get("caveats", [])[:5] if isinstance(item, str) and not re.search(r"\d", item)]
    return {"summary":result["summary"].strip(),"insights":accepted,"content_assets":assets,"caveats":caveats}


def local_ollama_narrative(evidence, model, endpoint, timeout):
    host = urlsplit(endpoint)
    if host.scheme != "http" or host.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("For privacy, the Ollama endpoint must be an HTTP localhost address.")
    instructions = (
        "Interpret only the supplied aggregate evidence. Never invent values, benchmarks, causes, or forecasts. "
        "Return JSON with keys summary, insights, content_assets, caveats. Each insight must include claim, evidence_ids, "
        "possible_explanation, and next_check. Every insight needs at least one valid evidence ID. "
        "Do not include any digits or numeric claims in claim prose; the application displays computed values separately. "
        "Include two content_assets: one stakeholder-ready summary and one short faceless-video voiceover script; "
        "each needs format, text, and one or more evidence_ids. Do not put digits or numeric claims in asset text. "
        "Keep observed facts separate from hypotheses and recommended checks. If evidence is insufficient, say so.\n\n"
        "AGGREGATE EVIDENCE ONLY:\n" + json.dumps(evidence, ensure_ascii=False)
    )
    payload = {"model":model,"messages":[{"role":"user","content":instructions}],"format":"json","stream":False}
    request = Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type":"application/json"}, method="POST")
    try:
        with urlopen(request, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (URLError, HTTPError, TimeoutError) as exc:
        raise RuntimeError(f"Could not reach local Ollama. Start Ollama, confirm the model is available, and retry: {exc}")
    response_text = body.get("message", {}).get("content", "")
    return validate_model_output(response_text, evidence)


def offline_narrative(analysis):
    facts=analysis["evidence"]
    top=facts["S01"]["value"]
    return {"mode":"offline deterministic demo","summary":"The workflow calculated a quality-cleared baseline and prepared category and monthly evidence for analyst review.","insights":[{"claim":f"{top} is the leading category by net sales in this sample.","evidence_ids":["S01","S02"],"possible_explanation":"This describes observed ranking only; it does not identify a cause.","next_check":"Review the category mix and unit economics before making an operational recommendation."}],"content_assets":[{"format":"stakeholder summary","text":f"The {top} category leads this synthetic sample by net sales. Review the category mix and unit economics before acting.","evidence_ids":["S01","S02"]},{"format":"faceless-video voiceover script","text":f"Here is a quick look at a synthetic retail dataset. The {top} category leads by net sales. That is an observed pattern, not a cause, so the next step is to check category mix and unit economics.","evidence_ids":["S01","S02"]}],"caveats":["All sample data are synthetic.","The offline narrative and content assets are deterministic demonstrations, not LLM responses."]}


def main():
    parser=argparse.ArgumentParser(description="Analyze a local CSV and optionally request an evidence-grounded narrative from local Ollama.")
    parser.add_argument("--input",default="sample_data.csv",help="CSV path; required columns are listed in the README.")
    parser.add_argument("--output",default="evidence_report.json",help="Output JSON report path.")
    parser.add_argument("--model",help="Ollama model already available locally, for example the model name shown by `ollama list`.")
    parser.add_argument("--ollama-url",default="http://127.0.0.1:11434/api/chat",help="Local Ollama chat endpoint.")
    parser.add_argument("--offline",action="store_true",help="Skip Ollama and create a deterministic demo narrative.")
    parser.add_argument("--timeout",type=int,default=120)
    args=parser.parse_args()
    try:
        analysis=analyze(load_rows(args.input))
        if args.offline:
            narrative=offline_narrative(analysis)
        else:
            if not args.model: parser.error("Provide --model for local Ollama, or use --offline for the deterministic demo.")
            narrative={"mode":"local Ollama; human review required",**local_ollama_narrative(analysis["evidence"],args.model,args.ollama_url,args.timeout)}
        report={"project":"EvidenceFirst","source_file":Path(args.input).name,"analysis":analysis,"narrative":narrative,"review_note":"Model text is advisory. Numeric results are calculated in Python; verify every cited evidence ID before using a claim."}
        Path(args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        print(json.dumps({"status":"complete","source_rows":analysis["population"]["source_rows"],"valid_rows":analysis["population"]["valid_rows"],"flagged_rows":analysis["population"]["flagged_rows"],"mode":narrative["mode"],"output":str(Path(args.output).resolve())},indent=2))
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"EvidenceFirst: {exc}",file=sys.stderr); return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


