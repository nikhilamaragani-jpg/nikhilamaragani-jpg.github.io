# Olist Excel Companion

A recruiter-ready workbook that extends the E-Commerce Operations & Customer Intelligence case study with transparent, formula-backed Excel analysis.

## Download and data files

- [Olist-Ecommerce-Excel-Companion.xlsx](Olist-Ecommerce-Excel-Companion.xlsx) — five-sheet analysis workbook with KPI overview, monthly trend, category mix, state performance, sources and QA notes.
- [monthly-aggregates.csv](monthly-aggregates.csv) — 24 observed month rows across the September 2016–September 2018 calendar span; November 2016 is retained as a visibly missing month rather than filled with zero.
- [category-aggregates.csv](category-aggregates.csv) — top 12 categories from the source-backed category ranking.
- [state-aggregates.csv](state-aggregates.csv) — all 27 customer states in the published project output.

The workbook includes Excel tables, structured formulas, KPI cards, conditional formatting, source and metric definitions, quality checks, and two charts. Reconciliation formulas confirm monthly revenue totals R$13,494,400.74 across 98,199 eligible orders; AOV is R$137.42.

## Workbook tabs

1. **Overview** — headline metrics with direct links to the supporting trends and QA definitions.
2. **Monthly Trend** — source aggregates by month with formula-backed running comparisons; the missing November 2016 period remains blank.
3. **Category Mix** — top 12 categories, with merchandise revenue and freight reported as distinct measures.
4. **State Performance** — the 27 available customer-state aggregates, including order/customer counts, on-time rate and average review score.
5. **Sources & QA** — source attribution, KPI definitions, dataset limitations and reconciliation checks.

## Metric and evidence boundaries

- Data comes from the public Olist Brazilian E-Commerce dataset, covering 2016–2018; it is a self-directed portfolio case study, not client work.
- Merchandise revenue is the sum of eligible order-item `price` values under the main project's documented inclusion rules. It is not payment value, profit or margin.
- The order-items source has no quantity field; no quantity is inferred.
- Freight value is a separate logistics measure and is not labeled cost or profit.
- The category sheet is deliberately a top-12 subset, not a complete category list.
- The workbook uses published aggregate tables. It does not reconstruct or distribute row-level order data. The raw source tables are not included.
- The monthly source table has no November 2016 observation. The workbook leaves the gap blank to avoid representing missing data as zero.

## Refresh and reproduce

Use the original source CSVs described in the parent project data guide, rerun the reproducible pipeline, then replace the three aggregate CSVs and refresh the Excel tables and charts. Recheck the totals and metric definitions in **Sources & QA** after any refresh.

Source: [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). See the parent project README for the analytical methodology and dashboard.
