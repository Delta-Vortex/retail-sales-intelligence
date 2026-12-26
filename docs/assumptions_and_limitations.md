# Assumptions, exclusions and limitations

## Decisions made for this assignment

The assignment is a simulated business request. These points were raised with the BI manager in the simulation before implementation.

| Question | Decision |
|---|---|
| Is headline revenue net or gross? | Net. Gross sales and cancelled sales are shown separately |
| Which time comparisons are used? | Month-on-month for complete months, and year-on-year for equal date ranges only |
| Which pipeline is official? | Power Query for the report. DuckDB is the independent check |
| Which lines count as revenue? | Products, delivery, gift vouchers, manual adjustments and discounts |
| Are duplicates removed? | No. They are kept, flagged and measured |
| Are profit and margin reported? | No. The source has no cost data |

## Assumptions

- An invoice number starting with `C` marks a cancellation, as the source page describes.
- Codes such as `AMAZONFEE`, `B` and `CRUK` are classified from their descriptions. The source has no code list.
- An order is an invoice with at least one gross sales line. An order that was later cancelled in full still counts.
- December 2010 is treated as a complete month. Its last transaction is on 23 December.

## Exclusions

- Marketplace fees, bank charges, bad debt, commission and samples: 153 rows, −£250,741.02.
- Zero-price rows: 2,515 rows.

## Limitations

- **No cost data.** Profit and margin cannot be calculated, and no estimates were made.
- **Just over one year of data.** Seasonality and annual growth cannot be established.
- **Transaction revenue, not accounting revenue.** See [business rules](business_rules.md#transaction-revenue-is-not-accounting-revenue).
- **Customer figures cover identified customers only**, so they leave out 16.9% of net revenue.
- **First-time customers are overstated in early months**, because purchases before December 2010 are not in the source.
- **Cancellations are not linked to their original sale.** A month's cancelled sales can relate to sales made in an earlier month.
- **Product rankings do not include reversals booked as manual lines.** This is known to affect product 22502.
- **The tax treatment of prices is not stated** by the source.
