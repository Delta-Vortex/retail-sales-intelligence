# Retail Sales Intelligence

An interactive Power BI report on 541,909 retail transactions, with every measure it shows checked against an independent SQL calculation.

> **Portfolio simulation.** The business request, the reviews and the "BI manager" are simulated. The data is a real, public dataset. This is not commercial work.

![Sales overview page](docs/images/01_sales_overview.png)

## The request

A commercial team works from raw transaction exports and needs one place to see sales trends, customers, products and markets.

## Key results

| | |
|---|---|
| Net revenue | £9,998,488.95 |
| Orders | 19,852 |
| Active customers with an ID | 4,334 |
| 1–9 December, year on year | +11.3% |
| Power BI figures matching SQL | 30,208 of 30,208 |

- **Autumn is the peak.** September to November 2011 brought in 36% of net revenue.
- **Some markets are one customer.** The Netherlands is the largest international market, but 98% of its revenue comes from a single customer.
- **Two orders make up half of cancelled sales.** Both were reversed within 16 minutes.

More in [findings and recommendations](docs/findings.md).

## The report

| Page | Question it answers |
|---|---|
| Sales overview | How much are we selling, and how is it changing? |
| [Product performance](docs/images/02_product_performance.png) | Which products drive revenue, and which are cancelled? |
| [Customer activity](docs/images/03_customer_activity.png) | Who is buying, and do they come back? |
| [Geographical markets](docs/images/04_geographical_markets.png) | Where does revenue come from outside the United Kingdom? |
| [Data quality](docs/images/05_data_quality.png) | What was in the source, and how was it treated? |

Month, market and country filters apply across all pages.

## How it works

```mermaid
flowchart LR
    A[UCI workbook] --> B[Power Query] --> C[Star schema and DAX] --> D[Power BI report]
    A --> E[DuckDB SQL] --> F[SQL results]
    C --> G{Reconciliation}
    F --> G
```

Power Query prepares the data for the report. DuckDB prepares it again from the original file, so a preparation error on either side shows up as a difference.

The reconciliation covers all measures shown in the report: in total, for each month and each country, for each product and customer listed, and for seven filter selections. Other filter combinations are not tested individually. See [validation](docs/validation.md).

## Run it

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\download_data.py
.venv\Scripts\python scripts\run_pipeline.py
.venv\Scripts\python -m pytest
```

To open the report with data, follow the [refresh guide](docs/refresh_guide.md).

## Documentation

| Document | Content |
|---|---|
| [Business rules](docs/business_rules.md) | Revenue definition and classification |
| [Data quality](docs/data_quality.md) | Issues found, treatment and duplicate sensitivity |
| [Data model](docs/data_model.md) | Star schema and design decisions |
| [Power Query](docs/power_query.md) | Transformations |
| [DAX measures](docs/dax_measures.md) | Every measure with its definition |
| [Validation](docs/validation.md) | Reconciliation method and results |
| [Assumptions and limitations](docs/assumptions_and_limitations.md) | What the figures can and cannot show |

## Limitations

The source has no cost data, so there is no profit or margin. It covers just over one year, and 24.9% of rows have no customer ID. Figures are transaction revenue, not recognised accounting revenue.

## Tools

Power BI Desktop (PBIP, PBIR and TMDL), Power Query, DAX, DuckDB, SQL and Python.

## Data source

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The source file is not included in this repository. It was cleaned, classified and aggregated for this project.
