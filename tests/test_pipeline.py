"""Checks on the prepared data. Run scripts/run_pipeline.py first."""
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

DATABASE = Path(__file__).resolve().parents[1] / "data" / "retail.duckdb"


@pytest.fixture(scope="module")
def one():
    con = duckdb.connect(str(DATABASE), read_only=True)
    yield lambda sql: con.execute(sql).fetchone()
    con.close()


def test_every_source_row_is_kept_once(one):
    assert one("SELECT count(*), count(DISTINCT source_row) FROM fact_transactions") == (541909, 541909)


def test_components_add_up_to_net_revenue_exactly(one):
    net, rebuilt = one("""SELECT net_revenue, gross_sales - cancelled_sales - discounts + manual_adjustments
                          FROM kpi_headline""")
    assert net == rebuilt


def test_net_revenue_recalculated_directly_from_raw(one):
    """Uses its own rule text, so a mistake in 01_prepare.sql is caught."""
    direct, = one(r"""SELECT sum(quantity * unit_price) FROM raw_transactions
                      WHERE unit_price <> 0
                        AND NOT regexp_matches(stock_code, '^(AMAZONFEE|BANK CHARGES|CRUK|B|S)$', 'i')""")
    assert direct == one("SELECT net_revenue FROM kpi_headline")[0]


def test_net_revenue_matches_approved_option_b(one):
    assert one("SELECT round(net_revenue, 0) FROM kpi_headline")[0] == Decimal("9998489")


def test_discounts_and_manual_lines_are_never_cancellations(one):
    assert one("""SELECT count(*) FROM fact_transactions
                  WHERE revenue_component = 'Cancelled sales'
                    AND line_class IN ('Discount', 'Manual adjustment')""") == (0,)


def test_component_signs(one):
    assert one("""SELECT count(*) FROM fact_transactions
                  WHERE (revenue_component = 'Gross sales' AND line_value <= 0)
                     OR (revenue_component IN ('Cancelled sales', 'Discounts') AND line_value >= 0)""") == (0,)


def test_unmapped_non_numeric_codes_are_known_products(one):
    """A new non-product code in the source would otherwise be ranked as a product."""
    assert one(r"""SELECT count(DISTINCT product_code) FROM fact_transactions
                   WHERE line_class = 'Product'
                     AND NOT regexp_matches(product_code, '^([0-9]{5}[A-Z]{0,2}|DCGS.*|PADS)$')""") == (0,)


def test_product_ranking_uses_products_only(one):
    assert one("""SELECT count(*) FROM kpi_products WHERE product_code IN
                  ('POST','DOT','C2','M','D','S','B','AMAZONFEE','BANK CHARGES','CRUK')
                  OR product_code LIKE 'GIFT_%'""") == (0,)


@pytest.mark.parametrize("view", ["kpi_monthly", "kpi_countries"])
def test_breakdowns_add_up_to_headline(one, view):
    assert one(f"SELECT sum(net_revenue) FROM {view}") == one("SELECT net_revenue FROM kpi_headline")


def test_partial_month_has_no_month_on_month_value(one):
    assert one("SELECT is_partial_month, net_revenue_mom FROM kpi_monthly ORDER BY month_start DESC LIMIT 1") == (True, None)


def test_dimension_keys_are_unique_and_complete(one):
    assert one("SELECT count(*) - count(DISTINCT product_code) FROM dim_product") == (0,)
    assert one("SELECT count(*) - count(DISTINCT customer_id) FROM dim_customer") == (0,)
    assert one("""SELECT count(*) FROM fact_transactions f
                  LEFT JOIN dim_product p USING (product_code) WHERE p.product_code IS NULL""") == (0,)


SEPARATE_MONTHS = "['2011-03-01', '2011-07-01', '2011-11-01']::DATE[]"


def test_report_measures_agree_with_headline_view(one):
    """Two separate SQL calculations of the same KPIs."""
    columns = """net_revenue, gross_sales, cancelled_sales, discounts, manual_adjustments, orders, units_sold,
                 active_customers, repeat_customers, net_product_revenue, average_order_value, international_share"""
    assert one(f"SELECT {columns} FROM report_measures(NULL, NULL)") == one(f"SELECT {columns} FROM kpi_headline")


def test_each_customer_is_first_time_in_exactly_one_month(one):
    total = sum(one(f"SELECT first_time_customers FROM report_measures(NULL, [DATE '{y}-{m:02d}-01'])")[0]
                for y, m in [(2010, 12)] + [(2011, m) for m in range(1, 13)])
    assert (total,) == one("SELECT active_customers FROM kpi_headline")


def test_first_time_customers_ignore_gaps_between_selected_months(one):
    """Months in between (April, for example) must not count. The first version of the DAX measure got this wrong."""
    separate = sum(one(f"SELECT first_time_customers FROM report_measures(NULL, [DATE '2011-{m}-01'])")[0]
                   for m in ("03", "07", "11"))
    assert one(f"SELECT first_time_customers FROM report_measures(NULL, {SEPARATE_MONTHS})") == (separate,)
    assert separate == 962


def test_non_consecutive_months_add_up(one):
    assert one(f"SELECT net_revenue FROM report_measures(NULL, {SEPARATE_MONTHS})") == one(
        "SELECT sum(net_revenue) FROM kpi_monthly WHERE month(month_start) IN (3, 7, 11)")


def test_united_kingdom_has_no_international_revenue(one):
    assert one("SELECT net_revenue_international FROM report_measures(['United Kingdom'], NULL)") == (None,)


def test_partial_month_selection_has_no_month_on_month(one):
    assert one("SELECT net_revenue_mom, orders_mom FROM report_measures(NULL, [DATE '2011-12-01'])") == (None, None)


def test_no_sales_in_the_later_period_is_a_fall_of_100_percent(one):
    """Australia sold in 1-9 December 2010 but not in 1-9 December 2011."""
    earlier, later, change = one("""SELECT yoy_net_revenue_2010, yoy_net_revenue_2011, yoy_change
                                    FROM report_measures(['Australia'], NULL)""")
    assert earlier > 0 and later is None and change == -1
