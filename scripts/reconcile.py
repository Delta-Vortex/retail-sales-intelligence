"""Compare figures exported from Power BI with the independent SQL results.

Input: validation/powerbi_export.tsv, the result of the DAX query
"Reconciliation export" copied from Power BI Desktop (see docs/validation.md).
Values are compared unrounded. The script fails on any difference or missing item.
Item names ignore upper and lower case, because the Power BI engine does too.
"""
import csv
from decimal import Decimal
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "validation" / "powerbi_export.tsv"
REPORT = ROOT / "validation" / "reconciliation.csv"
DATABASE = ROOT / "data" / "retail.duckdb"
# The export carries four decimals, and source amounts have at most three, so amounts must match exactly.
# The month-on-month ratio has more digits than that and is compared at four decimals.
RATIO_SCOPES = {"month_net_revenue_mom"}


def sql_results(con) -> dict:
    out = {}

    def add(scope, query):
        for item, value in con.execute(query).fetchall():
            if value is not None:
                out[(scope, str(item).casefold())] = Decimal(str(value))

    for name in ("net_revenue", "gross_sales", "cancelled_sales", "discounts", "manual_adjustments", "orders",
                 "units_sold", "active_customers", "repeat_customers", "net_revenue_identified",
                 "net_product_revenue", "net_revenue_international"):
        add("headline", f"SELECT '{name}', {name} FROM kpi_headline")
    add("component_rows", "SELECT revenue_component, row_count FROM kpi_revenue_components")
    add("component_value", "SELECT revenue_component, signed_value FROM kpi_revenue_components")
    for name in ("net_revenue", "gross_sales", "cancelled_sales", "orders", "active_customers", "net_revenue_mom"):
        add(f"month_{name}", f"SELECT month_start, {name} FROM kpi_monthly")
    add("country_net_revenue", "SELECT country, net_revenue FROM kpi_countries")
    add("product_net_revenue", "SELECT product_code, net_revenue FROM kpi_products")
    add("customer_net_revenue", "SELECT customer_id, net_revenue FROM kpi_customers")
    add("yoy_net_revenue", "SELECT year, net_revenue FROM kpi_yoy_1_9_december")
    for item, expression, check in (
        ("duplicate_copies", "row_count", 9), ("duplicate_net_revenue", "value", 10),
        ("missing_customer_rows", "row_count", 2), ("zero_price_rows", "row_count", 5)):
        add("quality", f"SELECT '{item}', {expression} FROM dq_summary WHERE id = {check}")
    return out


def powerbi_results() -> dict:
    with EXPORT.open(encoding="utf-8-sig", newline="") as handle:
        rows = [row for row in csv.reader(handle, delimiter="\t") if row][1:]
    out = {}
    for scope, item, value in rows:
        item = item.casefold()
        if (scope, item) in out:
            raise SystemExit(f"Duplicate item in the Power BI export: {scope} / {item}")
        out[(scope, item)] = Decimal(value)
    return out


def main() -> None:
    con = duckdb.connect(str(DATABASE), read_only=True)
    sql, pbi = sql_results(con), powerbi_results()
    summary = {}
    problems = []
    for key in sorted(sql.keys() | pbi.keys()):
        a, b = sql.get(key), pbi.get(key)
        if a is not None and key[0] in RATIO_SCOPES:
            a = round(a, 4)
        ok = a is not None and b is not None and a == b
        checked, passed, worst = summary.get(key[0], (0, 0, Decimal(0)))
        gap = abs(a - b) if a is not None and b is not None else Decimal(0)
        summary[key[0]] = (checked + 1, passed + ok, max(worst, gap))
        if not ok:
            problems.append((*key, a, b))
    with REPORT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["scope", "items_compared", "items_matching", "largest_difference"])
        writer.writerows([scope, *values] for scope, values in summary.items())
    for scope, (checked, passed, worst) in summary.items():
        print(f"{scope:26}{passed:>6} of {checked:<6} largest difference {worst}")
    for problem in problems[:25]:
        print("DIFFERENCE", *problem)
    if problems:
        raise SystemExit(f"{len(problems)} differences")
    print(f"All {len(sql)} figures match.")


if __name__ == "__main__":
    main()
