# Validation

## Approach

| | Power BI report | SQL check |
|---|---|---|
| Input | Original workbook | Original workbook |
| Preparation | Power Query | `scripts/run_pipeline.py`, `sql/01_prepare.sql` |
| Calculation | DAX | `sql/02_kpis.sql` |

The two sides share the written [business rules](business_rules.md) and nothing else.

## Reconciliation result

**8,328 of 8,328 figures match, with a largest difference of zero.** Amounts are compared at four decimals; the source has at most three, so nothing is rounded away. Month-on-month percentages are compared at four decimals.

| Area | Figures compared | Matching |
|---|---:|---:|
| Headline KPIs | 12 | 12 |
| Rows and value by revenue component | 12 | 12 |
| Monthly revenue, orders, customers and change | 76 | 76 |
| 1–9 December, 2010 and 2011 | 2 | 2 |
| Net revenue by country | 38 | 38 |
| Net revenue by product | 3,813 | 3,813 |
| Net revenue by customer | 4,371 | 4,371 |
| Data quality counts | 4 | 4 |

Evidence: [`powerbi_export.tsv`](../validation/powerbi_export.tsv), [`reconciliation.csv`](../validation/reconciliation.csv) and [`sql_results`](../validation/sql_results).

The comparison was also tested with planted errors. Changing one product by a penny and removing one country were both reported as differences.

## Refresh test

The report was opened from the project files with no data and refreshed twice in Power BI Desktop. The two full exports of 8,328 figures were identical, byte for byte. Between the two refreshes, only the layout, labels, colours and three display measures changed.

## Filter test

With Market set to International and Month set to March 2011, the report showed the same figures as SQL: 141 orders, 94 active customers and £124 thousand of net revenue (SQL: £123,559.69). The filters also carried over to the other pages.

## Automated tests

`python -m pytest` runs 12 checks on the SQL side. They cover row counts, component totals, a separate recalculation of net revenue from the raw table, signs, unknown product codes and key uniqueness.

## Repeat the reconciliation

1. Run `python scripts/run_pipeline.py`.
2. Open the report, click **Refresh**, then open **DAX query view**.
3. Run the query **Reconciliation export**, then choose **Copy > Entire table**.
4. Paste into an empty text file and save it as `validation/powerbi_export.tsv`.
5. Run `python scripts/reconcile.py`.

## What this does not prove

A match shows that both pipelines apply the rules in the same way. It does not show that the rules are the only reasonable choice, or that the source is correct.
