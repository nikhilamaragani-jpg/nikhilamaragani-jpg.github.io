# Retail Performance Analysis — Project Report

**Author:** Amaragani Nikhil Sai  
**Level:** Beginner to intermediate Excel case study  
**Data:** 124 synthetic order rows; no customer or company records  
**Status:** Completed self-directed portfolio project

## Executive summary

This workbook turns a flat retail order list into a traceable monthly and category performance view. It uses an Excel table, formula-backed calculations, category lookups, QA flags, monthly rollups, and charts. Five rows are flagged and excluded from the overview KPIs.

All values are illustrative units, not currency, observed business performance, or client results. Category target margins are practice assumptions.

## Business question

How can an analyst summarize order-level sales and gross profit while making input exceptions visible and keeping them out of headline KPIs?

## Workbook method

The Orders sheet preserves source inputs and calculates:

- Gross sales = units × unit price
- Discount amount = gross sales × discount rate
- Net sales = gross sales − discount amount
- Cost of goods sold = units × unit cost
- Gross profit = net sales − cost of goods sold
- Gross margin = gross profit ÷ net sales
- Target variance = gross margin − illustrative category target

The Overview sheet summarizes quality-cleared order count, net sales, gross profit, margin, monthly sales, and category performance. VLOOKUP maps category targets; SUMIFS and COUNTIFS support summaries; the Read Me sheet describes the fixed example range and how to extend it.

## Data-quality policy

The QA formula flags missing order IDs, dates, or regions; nonpositive units; discounts below zero or above 100%; nonpositive unit prices; negative unit costs; and duplicate order IDs. Both records that share a duplicate ID are marked Review. Only Valid rows feed the Overview KPIs.

| Finding | Rows excluded |
|---|---:|
| Duplicate order ID | 2 |
| Zero units | 1 |
| Discount above 100% | 1 |
| Missing region | 1 |
| **Total** | **5 of 124** |

The five exceptions remain in the source sheet for inspection.

## Verified sample results

Results were independently recalculated from the workbook input fields using the formulas and row-exclusion policy above.

| KPI | Result |
|---|---:|
| Valid rows | 119 |
| Net sales | 62,788.95 illustrative units |
| Gross profit | 21,913.15 illustrative units |
| Gross margin | 34.90% |

| Category | Valid rows | Net sales | Gross margin |
|---|---:|---:|---:|
| Home | 30 | 16,600.49 | 34.60% |
| Outdoor | 30 | 15,948.52 | 35.17% |
| Accessories | 29 | 15,065.47 | 34.71% |
| Technology | 15 | 7,689.48 | 33.81% |
| Office | 15 | 7,485.00 | 36.50% |

## Interpretation and limitations

This is a formula and reporting exercise. The synthetic rows cannot establish real business performance. Target margins are illustrative, not management-approved thresholds. A real recommendation would require validated business data, agreed KPI definitions, actual targets, and operating context such as returns and fulfillment costs.

The workbook covers a fixed 124-row practice range. When adding rows, extend the table, formulas, and summary ranges as described in Read Me. This project does not claim Power Query, VBA, a live data feed, or production deployment.

## Reproduce and inspect

1. Download and open the workbook in Excel so formulas recalculate.
2. Review the Orders sheet and filter QA status to Review.
3. Compare the Overview totals to the KPI table above.
4. Read the Read Me sheet before extending the sample.

Project page: https://nikhilamaragani-jpg.github.io/projects/excel-retail-analysis/  
Workbook: https://nikhilamaragani-jpg.github.io/projects/excel-retail-analysis/Retail-Performance-Analysis.xlsx
