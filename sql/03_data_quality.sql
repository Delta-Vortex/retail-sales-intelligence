CREATE OR REPLACE VIEW dq_summary AS
SELECT * FROM (
    SELECT 1 AS id, 'Source rows' AS check_name, count(*) AS row_count, sum(line_value) AS value FROM fact_transactions
    UNION ALL SELECT 2, 'Missing customer ID', count(*), sum(line_value) FROM fact_transactions WHERE customer_id IS NULL
    UNION ALL SELECT 3, 'Missing customer ID, within net revenue', count(*), sum(line_value) FROM revenue_lines WHERE customer_id IS NULL
    UNION ALL SELECT 4, 'Missing description', count(*), sum(line_value) FROM fact_transactions WHERE description IS NULL
    UNION ALL SELECT 5, 'Zero unit price', count(*), sum(line_value) FROM fact_transactions WHERE unit_price = 0
    UNION ALL SELECT 6, 'Negative unit price', count(*), sum(line_value) FROM fact_transactions WHERE unit_price < 0
    UNION ALL SELECT 7, 'Negative quantity outside cancellation invoices', count(*), sum(line_value) FROM fact_transactions WHERE quantity < 0 AND NOT is_cancellation_invoice
    UNION ALL SELECT 8, 'Cancellation invoice lines', count(*), sum(line_value) FROM fact_transactions WHERE is_cancellation_invoice
    UNION ALL SELECT 9, 'Exact duplicate copies', count(*), sum(line_value) FROM fact_transactions WHERE is_duplicate_copy
    UNION ALL SELECT 10, 'Exact duplicate copies, within net revenue', count(*), sum(line_value) FROM revenue_lines WHERE is_duplicate_copy
    UNION ALL SELECT 11, 'Descriptions with leading or trailing spaces', count(*), NULL FROM fact_transactions WHERE description <> trim(description)
    UNION ALL SELECT 12, 'Stock codes supplied in mixed case (distinct codes)', count(*), NULL
        FROM (SELECT product_code FROM fact_transactions GROUP BY 1 HAVING count(DISTINCT stock_code) > 1)
    UNION ALL SELECT 13, 'Customers recorded under more than one country (distinct customers)', count(*), NULL
        FROM (SELECT customer_id FROM fact_transactions WHERE customer_id IS NOT NULL GROUP BY 1 HAVING count(DISTINCT country) > 1)
    UNION ALL SELECT 14, 'Country recorded as Unspecified', count(*), sum(line_value) FROM fact_transactions WHERE country = 'Unspecified'
) ORDER BY id;

CREATE OR REPLACE VIEW dq_line_classes AS
SELECT line_class, product_code, revenue_component, count(*) AS row_count, sum(line_value) AS value
FROM fact_transactions WHERE line_class <> 'Product' GROUP BY ALL ORDER BY ALL;

CREATE OR REPLACE VIEW dq_large_reversed_orders AS
SELECT source_row, invoice_no, product_code, quantity, unit_price, line_value, invoice_date, customer_id
FROM fact_transactions WHERE invoice_no IN ('541431', 'C541433', '581483', 'C581484') ORDER BY source_row;
