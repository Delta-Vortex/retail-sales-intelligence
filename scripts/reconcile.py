"""Compare every measure shown in the report with independent SQL results.

Input: validation/powerbi_export.tsv, the result of the DAX query
"Reconciliation export" copied from Power BI Desktop (see docs/validation.md).

How values are compared:
- Amounts and counts must match exactly at the four decimals exported (the source has at most three).
- Averages may differ by 0.0001, because Power BI stores them as four-decimal currency values.
- Percentages are exported with ten decimals and may differ by 0.000000001.
- A blank in Power BI equals zero or no result in SQL, except for month-on-month and
  year-on-year changes, which must be blank exactly when SQL has no result.
Item names ignore upper and lower case, because the Power BI engine does too.
The script fails on any difference or missing item.
"""
import csv
from decimal import Decimal
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "validation" / "powerbi_export.tsv"
REPORT = ROOT / "validation" / "reconciliation.csv"
DATABASE = ROOT / "data" / "retail.duckdb"

AVERAGES = {"average_order_value", "net_revenue_per_customer"}
CHANGES = {"net_revenue_mom", "orders_mom", "yoy_change"}
PERCENTAGES = CHANGES | {"cancellation_rate", "product_cancellation_rate", "repeat_customer_rate",
                         "international_share", "share_rows_without_id", "share_of_net_revenue"}
CARD_COPIES = ("cancelled_sales", "discounts", "manual_adjustments")
THREE_MONTHS = ["2011-03-01", "2011-07-01", "2011-11-01"]


def sql_results(con) -> dict:
    out = {}
    all_countries = [r[0] for r in con.execute("SELECT DISTINCT country FROM raw_transactions ORDER BY 1").fetchall()]
    all_months = [str(r[0]) for r in con.execute("SELECT month_start FROM kpi_monthly").fetchall()]
    international = [c for c in all_countries if c not in ("United Kingdom", "Unspecified")]
    selections = {
        "all data": (None, None),
        "filter: Germany": (["Germany"], None),
        "filter: United Kingdom": (["United Kingdom"], None),
        "filter: December 2011": (None, ["2011-12-01"]),
        "filter: March, July and November 2011": (None, THREE_MONTHS),
        "filter: France, October 2011": (["France"], ["2011-10-01"]),
        "filter: Germany, March, July and November 2011": (["Germany"], THREE_MONTHS),
        "filter: International, March 2011": (international, ["2011-03-01"]),
        **{f"month: {m}": (None, [m]) for m in all_months},
        **{f"country: {c}": ([c], None) for c in all_countries},
    }
    for scope, (countries, months) in selections.items():
        cursor = con.execute("SELECT * FROM report_measures(?::VARCHAR[], ?::DATE[])", [countries, months])
        row = dict(zip([d[0] for d in cursor.description], cursor.fetchone()))
        row.update({f"{name}_card": row[name] for name in CARD_COPIES})
        for item, value in row.items():
            out[(scope, item)] = value

    def add(scope, query):
        out.update({(scope, str(item).casefold()): value for item, value in con.execute(query).fetchall()})

    add("country list: share_of_net_revenue",
        "SELECT country, net_revenue::DOUBLE / (SELECT net_revenue FROM kpi_headline)::DOUBLE FROM kpi_countries")
    for name in ("net_revenue", "gross_sales", "cancelled_sales", "units_sold"):
        add(f"product: {name}", f"SELECT product_code, {name} FROM kpi_products")
    add("product: cancellation_rate",
        "SELECT product_code, cancelled_sales::DOUBLE / nullif(gross_sales, 0)::DOUBLE FROM kpi_products")
    for name in ("net_revenue", "orders"):
        add(f"customer: {name}", f"SELECT customer_id, {name} FROM kpi_customers")
    for name, column in (("source_rows", "row_count"), ("line_value", "signed_value")):
        add(f"treatment: {name}", f"SELECT revenue_component, {column} FROM kpi_revenue_components")
    for name, column in (("source_rows", "row_count"), ("line_value", "value")):
        add(f"code: {name}", f"SELECT line_class || '|' || product_code || '|' || revenue_component, {column} FROM dq_line_classes")
    return out


def powerbi_results() -> dict:
    with EXPORT.open(encoding="utf-8-sig", newline="") as handle:
        rows = [row for row in csv.reader(handle, delimiter="\t") if row][1:]
    out = {}
    for scope, item, value in rows:
        key = (scope, item.casefold())
        if key in out:
            raise SystemExit(f"Duplicate item in the Power BI export: {key}")
        out[key] = None if value == "BLANK" else Decimal(value)
    return out


def measure_name(key) -> str:
    """List scopes such as 'product: net_revenue' name the measure in the scope, others in the item."""
    scope, item = key
    return scope.split(": ", 1)[1] if scope.startswith(("product:", "customer:", "country list:", "treatment:", "code:")) else item


def matches(measure, sql, pbi) -> bool:
    if measure in CHANGES and (sql is None or pbi is None):
        return sql is None and pbi is None
    sql, pbi = Decimal(str(sql or 0)), pbi or Decimal(0)
    if measure in PERCENTAGES:
        return abs(sql - pbi) <= Decimal("0.000000001")
    if measure in AVERAGES:
        return abs(sql - pbi) <= Decimal("0.0001")
    return sql == pbi


def main() -> None:
    con = duckdb.connect(str(DATABASE), read_only=True)
    sql, pbi = sql_results(con), powerbi_results()
    summary, problems = {}, []
    for key in sorted(sql.keys() | pbi.keys()):
        measure = measure_name(key)
        ok = key in sql and key in pbi and matches(measure, sql[key], pbi[key])
        area = key[0] if key[0].startswith(("all", "filter")) else key[0].split(":")[0]
        checked, passed = summary.get(area, (0, 0))
        summary[area] = (checked + 1, passed + ok)
        if not ok:
            problems.append((*key, "SQL:", sql.get(key, "missing"), "Power BI:", pbi.get(key, "missing")))
    with REPORT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["area", "figures_compared", "figures_matching"])
        writer.writerows([area, *values] for area, values in summary.items())
    for area, (checked, passed) in summary.items():
        print(f"{area:50}{passed:>7} of {checked}")
    for problem in problems[:25]:
        print("DIFFERENCE", *problem)
    if problems:
        raise SystemExit(f"{len(problems)} differences")
    print(f"All {len(sql)} figures match.")


if __name__ == "__main__":
    main()
