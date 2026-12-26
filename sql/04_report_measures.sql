-- Every measure shown in the report, calculated in SQL for any filter selection.
-- countries: list of country names, or NULL for all. months: list of month start dates, or NULL for all.
-- Only used for validation. Rules: docs/business_rules.md

CREATE OR REPLACE MACRO report_measures(countries, months) AS TABLE
WITH in_country AS (
    SELECT * FROM fact_transactions WHERE countries IS NULL OR list_contains(countries, country)
), selected AS (
    SELECT * FROM in_country
    WHERE months IS NULL OR list_contains(months, date_trunc('month', invoice_date)::DATE)
), sold AS (
    SELECT * FROM selected WHERE revenue_component = 'Gross sales'
), a AS (
    SELECT
        sum(line_value) FILTER (NOT starts_with(revenue_component, 'Excluded')) AS net_revenue,
        sum(line_value) FILTER (revenue_component = 'Gross sales')              AS gross_sales,
        -sum(line_value) FILTER (revenue_component = 'Cancelled sales')         AS cancelled_sales,
        -sum(line_value) FILTER (revenue_component = 'Discounts')               AS discounts,
        sum(line_value) FILTER (revenue_component = 'Manual adjustments')       AS manual_adjustments,
        sum(line_value) FILTER (line_class = 'Product')                         AS net_product_revenue,
        sum(line_value) FILTER (line_class = 'Product' AND revenue_component = 'Gross sales')      AS gross_product_sales,
        -sum(line_value) FILTER (line_class = 'Product' AND revenue_component = 'Cancelled sales') AS cancelled_product_sales,
        sum(line_value) FILTER (customer_id IS NOT NULL AND NOT starts_with(revenue_component, 'Excluded')) AS net_revenue_identified,
        sum(line_value) FILTER (customer_id IS NULL AND NOT starts_with(revenue_component, 'Excluded'))     AS net_revenue_without_id,
        sum(line_value) FILTER (country NOT IN ('United Kingdom', 'Unspecified')
                                AND NOT starts_with(revenue_component, 'Excluded')) AS net_revenue_international,
        sum(line_value) FILTER (is_duplicate_copy AND NOT starts_with(revenue_component, 'Excluded')) AS duplicate_net_revenue,
        sum(line_value)                                  AS line_value,
        count(*)                                         AS source_rows,
        count(*) FILTER (customer_id IS NULL)            AS rows_without_id,
        count(*) FILTER (unit_price = 0)                 AS zero_price_rows,
        count(*) FILTER (is_duplicate_copy)              AS duplicate_copies
    FROM selected
), b AS (
    SELECT count(DISTINCT invoice_no)                                       AS orders,
           sum(quantity) FILTER (line_class = 'Product')                    AS units_sold,
           count(DISTINCT product_code) FILTER (line_class = 'Product')     AS products_sold,
           count(DISTINCT customer_id)                                      AS active_customers
    FROM sold
), c AS (
    -- First-time: the customer's first purchase in the whole dataset falls in a selected month
    SELECT count(*) FILTER (invoices >= 2) AS repeat_customers,
           count(*) FILTER (months IS NULL OR list_contains(months, date_trunc('month', first_purchase_date)::DATE)) AS first_time_customers
    FROM (SELECT customer_id, count(DISTINCT invoice_no) AS invoices FROM sold WHERE customer_id IS NOT NULL GROUP BY 1)
    JOIN dim_customer USING (customer_id)
), p AS (
    -- Previous month: only for one selected month that is complete
    SELECT sum(line_value) FILTER (NOT starts_with(revenue_component, 'Excluded')) AS previous_net,
           count(DISTINCT invoice_no) FILTER (revenue_component = 'Gross sales')   AS previous_orders
    FROM in_country
    WHERE len(months) = 1 AND months[1]::DATE <> DATE '2011-12-01'
      AND date_trunc('month', invoice_date)::DATE = (months[1]::DATE - INTERVAL 1 MONTH)::DATE
), y AS (
    -- 1-9 December: ignores the month selection on purpose
    SELECT sum(line_value) FILTER (year(invoice_date) = 2010) AS yoy_net_revenue_2010,
           sum(line_value) FILTER (year(invoice_date) = 2011) AS yoy_net_revenue_2011
    FROM in_country
    WHERE month(invoice_date) = 12 AND day(invoice_date) <= 9 AND NOT starts_with(revenue_component, 'Excluded')
)
-- Changes: no sales in the later period is a fall of 100%, not a missing result.
-- No sales in the earlier period gives no result.
SELECT a.*, b.*, c.*, y.*,
       b.active_customers - c.first_time_customers                                    AS returning_customers,
       a.gross_sales::DOUBLE / nullif(b.orders, 0)                                    AS average_order_value,
       a.net_revenue_identified::DOUBLE / nullif(b.active_customers, 0)               AS net_revenue_per_customer,
       a.cancelled_sales::DOUBLE / nullif(a.gross_sales, 0)::DOUBLE                   AS cancellation_rate,
       a.cancelled_product_sales::DOUBLE / nullif(a.gross_product_sales, 0)::DOUBLE   AS product_cancellation_rate,
       c.repeat_customers::DOUBLE / nullif(b.active_customers, 0)                     AS repeat_customer_rate,
       a.net_revenue_international::DOUBLE / nullif(a.net_revenue, 0)::DOUBLE         AS international_share,
       a.rows_without_id::DOUBLE / nullif(a.source_rows, 0)                           AS share_rows_without_id,
       coalesce(a.net_revenue, 0)::DOUBLE / nullif(p.previous_net, 0)::DOUBLE - 1                  AS net_revenue_mom,
       b.orders::DOUBLE / nullif(p.previous_orders, 0) - 1                            AS orders_mom,
       coalesce(y.yoy_net_revenue_2011, 0)::DOUBLE / nullif(y.yoy_net_revenue_2010, 0)::DOUBLE - 1 AS yoy_change
FROM a, b, c, p, y;
