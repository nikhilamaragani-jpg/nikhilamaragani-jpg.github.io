# Olist Excel companion

**Real public Olist data · aggregate reconciliation tables**

This companion shows how an Excel workbook can support the E-Commerce Operations & Customer Intelligence case study without inventing order-level records. The CSV exports below preserve the existing repository's published aggregate grain.

## Files

- [`monthly-aggregates.csv`](monthly-aggregates.csv) — month-level merchandise revenue and distinct order counts.
- [`category-aggregates.csv`](category-aggregates.csv) — top category aggregates used for category concentration review.
- [`../dashboard/data/summary.json`](../dashboard/data/summary.json) — source-backed JSON summary used by the portfolio dashboard.

The raw Olist source tables are not redistributed in this repository. A full native Excel refresh or an advanced model would require the source CSVs described in [`../data/README.md`](../data/README.md).

## Workbook build guide

1. Open Excel and import `monthly-aggregates.csv` and `category-aggregates.csv` with **Data > Get Data > From Text/CSV**.
2. Convert both imports to Excel Tables; use names such as `tblMonthly` and `tblCategory`.
3. Keep months and categories as text dimensions. Do not treat the category totals as order lines.
4. Add a reconciliation block for:
   - total monthly revenue with `=SUM(tblMonthly[revenue])`
   - total monthly orders with `=SUM(tblMonthly[orders])`
   - maximum and minimum monthly revenue
   - a category revenue share with `=A2/SUM(tblCategory[revenue])`
5. Use `SUMIFS`, `COUNTIFS`, `VLOOKUP` or `XLOOKUP`, `IF`, and structured references where they improve traceability. Use `SUM` only on a dedicated reconciled aggregate table.
6. Build one monthly revenue line chart and one top-category bar chart. Label the month period, currency unit, and aggregate grain.
7. Add filters and a freeze pane to the monthly and category tables. Apply conditional formatting to outliers or reconciliation differences.
8. Add a **Read Me** sheet naming the source, reporting period, merchandise-revenue definition, exclusions, refresh steps, and limitations.

## Metric reconciliation

- Merchandise revenue is the source-backed sum of eligible order-item `price` values.
- The workbook baseline is R$13,494,400.74 across 98,199 sales-eligible orders.
- A month row is an aggregate; an order count is not a sum of order-item rows.
- Category aggregates remain at category grain. Do not infer cost, profit, margin, or quantities.
- Freight value is a separate logistics measure and is not profit or cost.
- `orders` in `monthly-aggregates.csv` are distinct order counts for the month.

## Refresh method

When the source tables are available locally:

1. Place them in a local `raw/` folder described by the project data guide.
2. Re-run the existing reproducible pipeline or refresh a Power Query model from the source CSVs.
3. Export only the approved month and category aggregates.
4. Refresh the Excel Tables, formulas, charts, and reconciliation block.
5. Confirm monthly revenue reconciles to R$13,494,400.74 and monthly/duplicate order counts reconcile to the documented eligibility rule.
6. Record the source refresh date and dataset period on the workbook Read Me sheet.

## Evidence boundary

This is a real public-data case study using the Olist Brazilian E-Commerce Public Dataset. It is not client work, and the available workbook-style evidence uses aggregate tables rather than reconstructed order-level rows.
