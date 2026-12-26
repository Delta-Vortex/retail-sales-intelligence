# Power Query transformations

The queries are in `powerbi/RetailSalesIntelligence.SemanticModel/definition`. They read only the original UCI workbook.

| Query | Loaded | What it does |
|---|---|---|
| `RawFilePath` | Parameter | Full path to the workbook |
| `stg_RawTransactions` | No | Opens the sheet, promotes headers, sets types and adds the source row number |
| `stg_ClassifiedTransactions` | No | Upper-cases product codes (R6), assigns line class (R2), calculates line value and assigns the revenue component (R3) |
| `FactTransactions` | Yes | Flags duplicate copies (R9), maps missing customer IDs to Unknown (R5) and removes the time of day |
| `DimProduct` | Yes | One row per code, with the most frequent sales description (R7) |
| `DimCustomer` | Yes | One row per customer ID with the first purchase date, plus Unknown |
| `DimCountry` | Yes | One row per country, grouped into United Kingdom, International and Unspecified |
| `DimDate` | Yes | Calendar with month labels and the partial-month flag (R8) |

## Details that matter

- **Codes and IDs are typed as text.** Some product and invoice codes contain letters.
- **`UnitPrice` and `LineValue` use the fixed decimal type**, so sums are exact.
- **Types are set with the `en-GB` locale**, so the result does not depend on the regional settings of the computer.
- **Duplicates are detected on the values as supplied**, before codes are upper-cased, to match the definition of an exact copy.
- **The order of the tests in `RevenueComponent` matters.** Discounts and manual lines are assigned before cancellations.
- **The model setting that turns cell errors into blanks is on** (the Power BI default). A conversion error would show up as a row-count or value difference in the reconciliation.
