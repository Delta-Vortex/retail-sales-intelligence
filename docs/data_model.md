# Data model

A star schema with one fact table and four dimensions. Every relationship is one-to-many and filters in one direction, from dimension to fact.

![Data model](images/data_model.png)

The same model in Power BI Desktop:

![Model view in Power BI Desktop](images/power_bi_model_view.png)

| Table | Grain | Rows |
|---|---|---:|
| `FactTransactions` | One row per source row, including rows excluded from revenue | 541,909 |
| `DimDate` | One row per day, 1 December 2010 to 31 December 2011 | 396 |
| `DimProduct` | One row per product code, including non-product codes | 3,958 |
| `DimCustomer` | One row per customer ID, plus an Unknown member | 4,373 |
| `DimCountry` | One row per country | 38 |

## Design decisions

- **All source rows are loaded.** `RevenueComponent` decides what counts, so the Data quality page can show excluded rows and the total always ties back to the source.
- **Line class is on the product dimension** because it depends only on the product code. Revenue component is on the fact table because it also depends on the invoice and the price.
- **Unknown customer member.** Rows without an ID point to it, so no fact row is left without a matching customer.
- **Amounts use fixed decimal numbers**, which hold four decimals exactly. Source prices have at most three, so totals carry no rounding error.
- **The calendar stops at the end of December 2011** and marks that month as partial.
