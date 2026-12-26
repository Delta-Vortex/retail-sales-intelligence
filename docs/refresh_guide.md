# Refresh the report

You need Windows and Power BI Desktop with support for Power BI projects (`.pbip`).

1. Download the source: `python scripts/download_data.py`. It checks that the file is the exact version this project was built on.
2. Open `powerbi/RetailSalesIntelligence.pbip`. The report opens without data, because data is not stored in the repository.
3. Go to **Home > Transform data > Edit parameters** and set `RawFilePath` to the full path of `data/raw/Online Retail.xlsx` on your computer.
4. Click **Home > Refresh**. The workbook is read several times. On the test computer this took between one and three minutes.
5. If a message says there are pending changes in your queries, click **Apply changes**. The data loads again and the figures stay the same.
6. Check the result: the Data quality page should show **541,909** source rows and the Sales overview page **£10.00M** net revenue.

Power BI needs a full path, so step 3 cannot be avoided on a new computer.
