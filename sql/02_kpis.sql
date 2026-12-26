-- Headline and breakdown KPIs. Amounts are exact decimals and are not rounded.

CREATE OR REPLACE VIEW kpi_revenue_components AS
SELECT revenue_component, count(*) AS row_count, sum(line_value) AS signed_value
FROM fact_transactions GROUP BY 1 ORDER BY 1;

CREATE OR REPLACE VIEW kpi_headline AS
WITH c AS (
    SELECT
        sum(line_value)                                                          AS net_revenue,
        sum(line_value) FILTER (revenue_component = 'Gross sales')               AS gross_sales,
        -sum(line_value) FILTER (revenue_component = 'Cancelled sales')          AS cancelled_sales,
        -sum(line_value) FILTER (revenue_component = 'Discounts')                AS discounts,
        sum(line_value) FILTER (revenue_component = 'Manual adjustments')        AS manual_adjustments,
        count(DISTINCT invoice_no) FILTER (revenue_component = 'Gross sales')    AS orders,
        sum(quantity) FILTER (revenue_component = 'Gross sales' AND line_class = 'Product') AS units_sold,
        count(DISTINCT customer_id) FILTER (revenue_component = 'Gross sales')   AS active_customers,
        sum(line_value) FILTER (customer_id IS NOT NULL)                         AS net_revenue_identified,
        sum(line_value) FILTER (line_class = 'Product')                          AS net_product_revenue,
        sum(line_value) FILTER (country NOT IN ('United Kingdom', 'Unspecified')) AS net_revenue_international
    FROM revenue_lines
), r AS (
    SELECT count(*) FILTER (n > 1) AS repeat_customers
    FROM (SELECT customer_id, count(DISTINCT invoice_no) AS n FROM revenue_lines
          WHERE customer_id IS NOT NULL AND revenue_component = 'Gross sales' GROUP BY 1)
)
SELECT c.*,
       r.repeat_customers,
       c.cancelled_sales::DOUBLE / c.gross_sales::DOUBLE          AS cancellation_rate,
       c.gross_sales::DOUBLE / c.orders                           AS average_order_value,
       r.repeat_customers::DOUBLE / c.active_customers            AS repeat_customer_rate,
       c.net_revenue_identified::DOUBLE / c.active_customers      AS net_revenue_per_customer,
       c.net_revenue_international::DOUBLE / c.net_revenue::DOUBLE AS international_share
FROM c CROSS JOIN r;

CREATE OR REPLACE VIEW kpi_monthly AS
WITH m AS (
    SELECT date_trunc('month', invoice_date)::DATE AS month_start,
           sum(line_value) AS net_revenue,
           sum(line_value) FILTER (revenue_component = 'Gross sales') AS gross_sales,
           coalesce(-sum(line_value) FILTER (revenue_component = 'Cancelled sales'), 0) AS cancelled_sales,
           coalesce(-sum(line_value) FILTER (revenue_component = 'Discounts'), 0) AS discounts,
           coalesce(sum(line_value) FILTER (revenue_component = 'Manual adjustments'), 0) AS manual_adjustments,
           count(DISTINCT invoice_no) FILTER (revenue_component = 'Gross sales') AS orders,
           count(DISTINCT customer_id) FILTER (revenue_component = 'Gross sales') AS active_customers
    FROM revenue_lines GROUP BY 1
)
SELECT *, month_start = DATE '2011-12-01' AS is_partial_month,
       CASE WHEN month_start <> DATE '2011-12-01'
            THEN net_revenue::DOUBLE / lag(net_revenue) OVER (ORDER BY month_start)::DOUBLE - 1 END AS net_revenue_mom
FROM m ORDER BY month_start;

-- The only like-for-like year-on-year window in the source
CREATE OR REPLACE VIEW kpi_yoy_1_9_december AS
SELECT year(invoice_date) AS year, count(DISTINCT invoice_date::DATE) AS trading_days,
       sum(line_value) AS net_revenue,
       sum(line_value) FILTER (revenue_component = 'Gross sales') AS gross_sales,
       count(DISTINCT invoice_no) FILTER (revenue_component = 'Gross sales') AS orders
FROM revenue_lines
WHERE month(invoice_date) = 12 AND day(invoice_date) <= 9
GROUP BY 1 ORDER BY 1;

CREATE OR REPLACE VIEW kpi_products AS
SELECT f.product_code, p.product_name, sum(f.line_value) AS net_revenue,
       sum(f.line_value) FILTER (f.revenue_component = 'Gross sales') AS gross_sales,
       coalesce(-sum(f.line_value) FILTER (f.revenue_component = 'Cancelled sales'), 0) AS cancelled_sales,
       sum(f.quantity) FILTER (f.revenue_component = 'Gross sales') AS units_sold
FROM revenue_lines f JOIN dim_product p USING (product_code)
WHERE f.line_class = 'Product'
GROUP BY ALL ORDER BY net_revenue DESC, f.product_code;

CREATE OR REPLACE VIEW kpi_countries AS
SELECT country, sum(line_value) AS net_revenue,
       count(DISTINCT invoice_no) FILTER (revenue_component = 'Gross sales') AS orders,
       count(DISTINCT customer_id) FILTER (revenue_component = 'Gross sales') AS active_customers
FROM revenue_lines GROUP BY 1 ORDER BY net_revenue DESC;

CREATE OR REPLACE VIEW kpi_customers AS
SELECT customer_id, sum(line_value) AS net_revenue,
       count(DISTINCT invoice_no) FILTER (revenue_component = 'Gross sales') AS orders
FROM revenue_lines WHERE customer_id IS NOT NULL
GROUP BY 1 ORDER BY net_revenue DESC, customer_id;
