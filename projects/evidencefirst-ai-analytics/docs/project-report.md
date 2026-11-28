# EvidenceFirst — AI-Assisted Analytics Workbench

**Author:** Amaragani Nikhil Sai  
**Type:** Self-directed analytics product prototype  
**Data:** Reproducibly generated synthetic order sample  
**Status:** Offline workflow executed; optional local-model path remains unverified

## Executive summary

EvidenceFirst separates calculation from interpretation. Python and browser code validate the input and calculate the KPIs. The public browser demo is deterministic: it does not call an AI model or upload the CSV. A separate optional Python workflow can send aggregate evidence to a model hosted on the user's own Ollama instance; the response is advisory and requires human review.

## Workflow and product design

1. **Profile:** Check the required CSV fields, exact ISO dates, numeric values, duplicate IDs, and impossible values.
2. **Calculate:** Exclude flagged rows and calculate eligible order count, net sales, gross profit, margin, category summaries, and monthly trends.
3. **Constrain:** Prepare aggregate metrics and grouped summaries with stable evidence IDs. The prompt does not contain raw rows, order IDs, or customer information.
4. **Review:** Reject unknown evidence IDs and digit-based model assertions in generated claims and supporting prose. The analyst remains accountable for the final interpretation.

The browser view provides CSV import, category and region filters, KPI cards, quality flags, a monthly trend, category comparison, and a copyable evidence packet. The Python companion writes a JSON report and has an optional localhost Ollama adapter.

## Included sample results

The included sample has 184 generated records, 179 eligible rows, and 5 flagged rows. Duplicate policy excludes both records sharing a repeated order ID.

| Measure | Result |
|---|---:|
| Valid rows | 179 |
| Net sales | 87,319.11 illustrative units |
| Gross profit | 32,311.97 illustrative units |
| Gross margin | 37.0% |
| Flagged and excluded | 5 |

The quality review identifies 2 duplicate-ID rows, 2 rows with invalid sales/cost/units, and 1 invalid-date row.

| Category | Eligible rows | Net sales | Gross margin |
|---|---:|---:|---:|
| Outdoor | 35 | 17,970.65 | 36.39% |
| Home | 36 | 17,744.93 | 37.21% |
| Office | 36 | 17,338.11 | 37.20% |
| Accessories | 36 | 17,227.04 | 37.37% |
| Technology | 36 | 17,038.38 | 36.88% |

These results describe only the synthetic sample. They are not a market benchmark, causal explanation, or business recommendation.

## Validation and verification

The offline Python CLI ran against the included data and generated a JSON report. Seven automated tests passed, covering sample reconciliation, blank/non-finite numbers, strict date format, malformed headers and row widths, and rejection of numeric model assertions. Browser JavaScript syntax passed validation.

The optional live Ollama workflow was not run during this review. No model-quality, speed, or production-use claim is made.

## Privacy and scope

- Browser-uploaded CSV calculations run within the current browser session.
- The public browser demo does not send data to a server or model.
- The optional Python adapter accepts localhost endpoints and sends grouped aggregate evidence only; raw rows and identifiers are excluded.
- This is a self-directed learning prototype, not client work, a hosted service, or a production LLM application.
- Numeric-claim filtering is conservative; it does not prove every nonnumeric model explanation is correct.

## Reproduce locally

From this project folder:

    python generate_sample.py
    python app.py --input sample_data.csv --offline --output evidence_report.json
    python -m unittest -v test_app.py

For optional local interpretation, install and run Ollama, choose a local model, and pass its exact name to app.py. The endpoint must be localhost. Review the response and its cited evidence before reusing it.

Project page: https://nikhilamaragani-jpg.github.io/projects/evidencefirst-ai-analytics/  
Source and sample data: https://github.com/nikhilamaragani-jpg/nikhilamaragani-jpg.github.io/tree/main/projects/evidencefirst-ai-analytics
