# EvidenceFirst — AI-Assisted Analytics Workbench

**A self-directed analytics product prototype that keeps metric calculation deterministic and uses AI only to interpret a small, traceable evidence packet.**

[Open the interactive demonstration](./index.html) · [Read the project report](./docs/project-report.md) · [Browse the source](.) · [Ollama chat API](https://docs.ollama.com/api/chat)

## Why this project

This project extends practical Excel and applied-AI learning into a complete analyst workflow: profile a dataset, identify quality issues, calculate business metrics, prepare evidence-linked content, and keep a person responsible for review. It is a portfolio learning project using synthetic data, not a production service or client engagement.

## The workflow

```text
Local CSV
   ↓
Schema + data-quality checks ──→ flagged rows excluded
   ↓
Deterministic KPI and segment calculations
   ↓
Aggregate evidence packet with stable IDs
   ↓
Optional local Ollama narrative (no cloud API key)
   ↓
Evidence-ID checks + human review
```

### What the prototype demonstrates

- Browser dashboard with local CSV import, category/region filters, KPI cards, monthly trend, category comparison, and visible quality flags.
- CSV contract checks for required columns, normalized duplicate headers, malformed row widths, missing fields, strict YYYY-MM-DD dates, duplicate order IDs, blank/non-finite numeric values, negative sales/costs, and nonpositive units.
- A clear population rule: every row with a duplicate `order_id` is excluded; only quality-cleared rows contribute to the KPIs.
- Python analytics with explicit metric definitions and category/month summaries.
- An optional local-model workflow that sends aggregated metrics only, asks for structured JSON, rejects unknown evidence IDs, and rejects digit-based numeric assertions in generated summaries, claims, supporting text, and content assets. Numeric values remain calculated by Python.
- Evidence-linked content drafts: a stakeholder summary and short faceless-video voiceover script. The optional model must cite known evidence IDs and avoid new numeric claims; offline mode demonstrates the same formats without pretending to be AI-generated.
- A local deterministic mode to reproduce the report without a model.

## Try the public demonstration

Open `index.html` through GitHub Pages. It loads the bundled synthetic sample. Use the controls to filter the dashboard or select a CSV with these headers:

```text
order_id,order_date,region,category,net_sales,cost,units
```

The browser demo calculates metrics locally. “Prepare evidence packet” creates a copyable prompt; it does not send the packet to an AI service.

## Run the Python companion

The core analysis uses only Python's standard library.

```bash
python generate_sample.py
python app.py --input sample_data.csv --offline --output evidence_report.json
python -m unittest -v test_app.py
```

For optional AI interpretation, install and start Ollama locally, download a model supported by your computer, and use its exact local model name:

```bash
ollama list
python app.py --input sample_data.csv --model MODEL_NAME --output evidence_report.json
```

Replace `MODEL_NAME` with the exact local model name shown by `ollama list`. The companion calls `http://127.0.0.1:11434/api/chat` and requires a localhost endpoint. It sends only aggregated metrics and category/month summaries to the local Ollama service; it does not send raw rows, order IDs, or customer information. The model output is advisory and requires human review. The app's structured JSON request uses Ollama's documented chat endpoint and JSON response format: [Ollama API documentation](https://docs.ollama.com/api/chat).

## Metric definitions

| Metric | Definition |
|---|---|
| Valid orders | Count of unique rows that pass the data-quality rules |
| Net sales | Sum of supplied `net_sales` for eligible rows |
| Gross profit | Eligible net sales less supplied cost |
| Gross margin | Gross profit divided by net sales; unavailable when net sales are zero |
| Category net sales | Sum of eligible net sales by category |
| Monthly gross profit | Eligible monthly net sales less eligible monthly cost |

The workflow does not infer causality, forecasts, market benchmarks, or business targets from this sample. It keeps observed measurements separate from explanations and suggested next checks.

## Verification

The offline CLI was run against the included sample and generated a JSON evidence report. Seven automated tests passed for sample reconciliation, non-finite and blank numeric values, strict dates, malformed CSV headers and row widths, and numeric model-claim rejection. Browser JavaScript passed a syntax check. The optional live Ollama path was not run during this review.

## Data and limitations

- `sample_data.csv` is synthetic, reproducibly generated, and contains no personal information.
- Four inserted exception cases trigger five flagged rows. One duplicates an existing order ID, so both copies are excluded.
- The browser demonstration uses deterministic calculations and does not call an AI model.
- The offline narrative and content assets are deterministic demonstrations, not LLM responses.
- The optional Ollama path has not been run against a live model in this environment. Model output quality and speed vary by model and hardware.
- This prototype is not a production data platform, a deployed LLM service, or a substitute for analyst review.

## Files

- `index.html`, `styles.css`, `app.js` — static interactive dashboard.
- `app.py` — local analysis and optional Ollama adapter.
- `generate_sample.py`, `sample_data.csv` — reproducible synthetic source data.

## Skills evidenced

Data preparation · Excel-to-analytics workflow design · KPI definitions · quality controls · Python · CSV handling · privacy-aware AI prompting · structured outputs · evidence review · concise analytical communication.

