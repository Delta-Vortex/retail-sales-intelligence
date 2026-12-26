"""Independent DuckDB pipeline: raw workbook -> prepared tables -> KPI results.

It reads only the original workbook. It never reads anything produced by Power BI.
"""
from pathlib import Path

import duckdb
import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "data" / "raw" / "Online Retail.xlsx"
DATABASE = ROOT / "data" / "retail.duckdb"
RESULTS = ROOT / "validation" / "sql_results"
COLUMNS = ["source_row", "invoice_no", "stock_code", "description", "quantity",
           "invoice_date", "unit_price", "customer_id", "country"]


def text(value):
    return None if value is None else str(value)


def load_raw(con: duckdb.DuckDBPyConnection) -> None:
    """Load every row as supplied. Codes, IDs and prices are read as text so prices become exact decimals."""
    sheet = openpyxl.load_workbook(WORKBOOK, read_only=True).worksheets[0]
    rows = sheet.iter_rows(min_row=2, values_only=True)
    frame = pd.DataFrame(
        [(n, text(r[0]), text(r[1]), text(r[2]), r[3], r[4], text(r[5]), text(r[6]), text(r[7]))
         for n, r in enumerate(rows, start=2)],
        columns=COLUMNS,
    )
    con.register("frame", frame)
    con.execute("""
        CREATE OR REPLACE TABLE raw_transactions AS
        SELECT source_row::INTEGER AS source_row, invoice_no::VARCHAR AS invoice_no,
               stock_code::VARCHAR AS stock_code, description::VARCHAR AS description,
               quantity::INTEGER AS quantity, invoice_date::TIMESTAMP AS invoice_date,
               unit_price::DECIMAL(18, 4) AS unit_price,
               customer_id::VARCHAR AS customer_id, country::VARCHAR AS country
        FROM frame
    """)


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DATABASE))
    print("Loading raw workbook ...")
    load_raw(con)
    for script in ("01_prepare.sql", "02_kpis.sql", "03_data_quality.sql", "04_report_measures.sql"):
        print(f"Running sql/{script}")
        con.execute((ROOT / "sql" / script).read_text(encoding="utf-8"))
    views = [r[0] for r in con.execute(
        "SELECT view_name FROM duckdb_views() WHERE view_name LIKE 'kpi_%' OR view_name LIKE 'dq_%' ORDER BY 1"
    ).fetchall()]
    for view in views:
        con.table(view).df().to_csv(RESULTS / f"{view}.csv", index=False, lineterminator="\n")
    print(f"Wrote {len(views)} result files to {RESULTS.relative_to(ROOT)}")
    print(con.table("kpi_headline").df().T.to_string(header=False))


if __name__ == "__main__":
    main()
