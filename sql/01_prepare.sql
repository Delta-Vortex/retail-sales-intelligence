-- Independent preparation from raw_transactions. Rules: docs/business_rules.md
-- No row is deleted: rows outside revenue are labelled, so counts always reconcile to the source.

CREATE OR REPLACE TABLE fact_transactions AS
WITH classified AS (
    SELECT
        *,
        upper(stock_code) AS product_code,
        starts_with(invoice_no, 'C') AS is_cancellation_invoice,
        CASE
            WHEN upper(stock_code) IN ('POST', 'DOT', 'C2')                          THEN 'Delivery'
            WHEN upper(stock_code) = 'M'                                             THEN 'Manual adjustment'
            WHEN upper(stock_code) = 'D'                                             THEN 'Discount'
            WHEN starts_with(upper(stock_code), 'GIFT_')                             THEN 'Gift voucher'
            WHEN upper(stock_code) IN ('AMAZONFEE', 'BANK CHARGES', 'CRUK', 'B', 'S') THEN 'Non-sales entry'
            ELSE 'Product'
        END AS line_class,
        quantity * unit_price AS line_value,
        -- R9: exact copies across all eight source columns, as supplied
        row_number() OVER (
            PARTITION BY invoice_no, stock_code, description, quantity,
                         invoice_date, unit_price, customer_id, country
            ORDER BY source_row
        ) > 1 AS is_duplicate_copy
    FROM raw_transactions
)
SELECT
    *,
    CASE
        WHEN line_class = 'Non-sales entry'   THEN 'Excluded: non-sales entry'
        WHEN unit_price = 0                   THEN 'Excluded: zero price'
        WHEN line_class = 'Discount'          THEN 'Discounts'
        WHEN line_class = 'Manual adjustment' THEN 'Manual adjustments'
        WHEN is_cancellation_invoice          THEN 'Cancelled sales'
        ELSE 'Gross sales'
    END AS revenue_component
FROM classified;

CREATE OR REPLACE VIEW revenue_lines AS
SELECT * FROM fact_transactions WHERE NOT starts_with(revenue_component, 'Excluded');

-- R12: most frequent description on gross sales lines, ties resolved alphabetically
CREATE OR REPLACE TABLE dim_product AS
WITH names AS (
    SELECT product_code, trim(description) AS product_name, count(*) AS uses
    FROM fact_transactions
    WHERE revenue_component = 'Gross sales' AND description IS NOT NULL
    GROUP BY ALL
), ranked AS (
    SELECT *, row_number() OVER (PARTITION BY product_code ORDER BY uses DESC, product_name) AS rn FROM names
)
SELECT p.product_code, coalesce(r.product_name, '(no sales description)') AS product_name, p.line_class
FROM (SELECT DISTINCT product_code, line_class FROM fact_transactions) p
LEFT JOIN ranked r ON r.product_code = p.product_code AND r.rn = 1;

CREATE OR REPLACE TABLE dim_customer AS
SELECT customer_id, min(invoice_date)::DATE AS first_purchase_date
FROM fact_transactions
WHERE customer_id IS NOT NULL AND revenue_component = 'Gross sales'
GROUP BY customer_id;
