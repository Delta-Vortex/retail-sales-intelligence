# Data quality

Profiled from the original workbook (541,909 rows, 1 December 2010 to 9 December 2011). The checks are in `sql/03_data_quality.sql`, with results in `validation/sql_results/dq_summary.csv`.

## Findings and treatment

| Issue | Rows | Effect | Treatment |
|---|---:|---|---|
| Missing customer ID | 135,080 (24.9%) | £1,690,654.71 of net revenue (16.9%) | Kept in revenue, left out of customer KPIs |
| Missing description | 1,454 | None: all have a zero price | Excluded with zero-price rows |
| Zero unit price | 2,515 | None on revenue | Excluded from sales, kept for auditing. Many descriptions read like stock adjustments, such as "damages" or "check" |
| Negative unit price | 2 | −£22,124.12 | Bad-debt entries, excluded |
| Negative quantity outside a cancellation invoice | 1,336 | None: all have a zero price | Excluded with zero-price rows |
| Exact duplicate copies | 5,268 | £21,750.72 of net revenue (5,262 rows) | Kept and flagged |
| Codes supplied in upper and lower case | 112 codes | Would split product totals | Converted to upper case |
| Descriptions with extra spaces | 113,452 | Would split product names | Trimmed for product names |
| Customers under more than one country | 8 customers | Small | Country taken from each transaction |
| Country "Unspecified" | 446 | £4,749.79 | Kept, shown as its own market |

## The source page says there are no missing values

The [UCI page](https://archive.ics.uci.edu/dataset/352/online+retail) marks the dataset, and each variable in it, as having no missing values. The file contradicts this: `CustomerID` is empty in 135,080 rows and `Description` in 1,454. This project follows the file.

## Sensitivity: exact duplicates

Removing every second and later copy would lower net revenue by **£21,750.72 (0.22%)**, from £9,998,488.95 to £9,976,738.23.

They are kept because the source has no line number, so nothing shows whether a repeat is an error or the same item entered twice on one invoice.

## Two very large reversed orders

| Order | Product | Quantity | Value | Cancelled after |
|---|---|---:|---:|---|
| 581483 | 23843 Paper Craft, Little Birdie | 80,995 | £168,469.60 | 12 minutes |
| 541431 | 23166 Medium Ceramic Top Storage Jar | 74,215 | £77,183.60 | 16 minutes |

Together they add **£245,653.20** to both gross and cancelled sales, half of all cancelled sales. Net revenue is not affected. Without them, the cancellation rate would be 2.4% instead of 4.6%. They also inflate units sold by 155,210.

## A product reversed through a manual line

Invoice 556444 sold 60 units of product 22502 for £38,970. Three minutes later, invoice C556445 shows a manual line of −£38,970 for the same customer. Headline revenue is correct, but product 22502 keeps the full amount, so its £51,041 net revenue and its place in the product ranking are overstated. The link between the two invoices is an inference from the customer, amount and time.
