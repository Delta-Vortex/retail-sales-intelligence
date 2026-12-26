# Validation

## Approach

| | Power BI report | SQL check |
|---|---|---|
| Input | Original workbook | Original workbook |
| Preparation | Power Query | `scripts/run_pipeline.py`, `sql/01_prepare.sql` |
| Calculation | DAX | `sql/02_kpis.sql` |

The two sides share the written [business rules](business_rules.md) and nothing else.

## Reconciliation result

**30,208 of 30,208 figures match.** The export covers every measure shown in the report, 39 values per selection, including averages, percentages, first-time and returning customers.

| Selection | Figures compared | Matching |
|---|---:|---:|
| All data | 39 | 39 |
| Each of the 13 months | 507 | 507 |
| Each of the 38 countries | 1,482 | 1,482 |
| Seven filter selections (below) | 273 | 273 |
| Share of net revenue by country | 38 | 38 |
| Five measures for each of 3,813 products | 19,065 | 19,065 |
| Two measures for each of 4,371 customers | 8,742 | 8,742 |
| Rows and value by treatment and by non-product code | 62 | 62 |

How values are compared:

- **Amounts and counts** must be equal at four decimals. The source has at most three, so nothing is rounded away.
- **Averages** may differ by £0.0001, because Power BI stores them with four decimals.
- **Percentages** may differ by 0.000000001.
- **Blank and zero** count as equal, except for month-on-month and year-on-year changes. Those must be blank exactly when SQL has no result.

Evidence: [`powerbi_export.tsv`](../validation/powerbi_export.tsv), [`reconciliation.csv`](../validation/reconciliation.csv) and [`sql_results`](../validation/sql_results). The SQL is in [`04_report_measures.sql`](../sql/04_report_measures.sql).

The comparison was also tested with planted errors: a customer count changed by one, an average changed by two pence, and a month-on-month figure added to December 2011. All three were reported.

## Filter tests

Each selection was checked in two ways: all 39 values were compared with SQL, and the first five were also selected by hand in the live report.

| Selection | Expected | Result | Net revenue | Orders | Active customers | Screenshot |
|---|---|---|---:|---:|---:|---|
| Germany | Figures for Germany only | Pass | £221,698.21 | 451 | 94 | [View](images/filter_tests/1_germany.png) |
| United Kingdom | No international revenue | Pass: blank | £8,438,547.38 | 17,941 | 3,916 | [View](images/filter_tests/2_united_kingdom.png) |
| December 2011 | No month-on-month figure | Pass: blank | £464,176.41 | 818 | 614 | [View](images/filter_tests/3_december_2011.png) |
| March, July and November 2011 | Only the selected months are added up | Pass after a fix (below) | £2,866,772.84 | 5,660 | 2,513 | [Overview](images/filter_tests/4_march_july_november_overview.png), [customers](images/filter_tests/4_march_july_november_customers.png) |
| France, October 2011 | Same as the matching SQL query | Pass | £25,032.04 | 33 | 27 | [View](images/filter_tests/5_france_october_2011.png) |
| Germany; March, July and November 2011 | Same as the matching SQL query | Pass | £55,936.03 | 129 | 56 | |
| International, March 2011 | Same as the matching SQL query | Pass | £123,559.69 | 141 | 94 | |

### Defect found and fixed: first-time customers across separate months

The first version of `First-time Customers` used every date between the first and last selected month. With March, July and November 2011 selected, it returned 1,502 instead of 962, because it also counted customers who first bought in the months between.

The measure now uses only the selected dates. No figure displayed in the report was wrong, because the customer chart calculates each month separately. A total across separate months would have been.

## Refresh test

The report was opened from the project files with no data and refreshed twice in Power BI Desktop. The two full exports, 8,328 figures each at that stage, were identical, byte for byte. Between the two refreshes, only the layout, labels, colours and three display measures changed.

## Filter test

With Market set to International and Month set to March 2011, the report showed the same figures as SQL: 141 orders, 94 active customers and £124 thousand of net revenue (SQL: £123,559.69). The filters also carried over to the other pages.

## Automated tests

`python -m pytest` runs 19 checks on the SQL side. They cover row counts, component totals, a separate recalculation of net revenue from the raw table, signs, unknown product codes, key uniqueness and the filter selections.

## Repeat the reconciliation

1. Run `python scripts/run_pipeline.py`.
2. Open the report, click **Refresh**, then open **DAX query view**.
3. Run the query **Reconciliation export**, then choose **Copy > Entire table**.
4. Paste into an empty text file and save it as `validation/powerbi_export.tsv`.
5. Run `python scripts/reconcile.py`.

## What this does not prove

- **Not every filter combination is tested.** Every month and every country is tested on its own, plus the seven selections above.
- **Chart drawing is checked by eye.** The reconciliation covers the values behind the visuals.
- **A match does not make the rules right.** It shows that both pipelines apply the same rules in the same way, not that the rules are the only reasonable choice or that the source is correct.
