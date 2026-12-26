# Business rules

Both pipelines implement these rules separately: Power Query in the semantic model and SQL in `sql/01_prepare.sql`. Neither reads the other's output.

## Rules

| ID | Rule |
|---|---|
| R1 | Every source row is kept. Rows outside revenue are labelled, not deleted, so row counts always reconcile to the source. |
| R2 | Each row gets a **line class** from its product code (table below). |
| R3 | Each row gets one **revenue component** (table below). |
| R4 | Net revenue = gross sales − cancelled sales − discounts + manual adjustments. |
| R5 | Rows without a customer ID stay in revenue and are left out of customer KPIs. |
| R6 | Product codes are converted to upper case. |
| R7 | A product's name is its most frequent description on gross sales lines. Ties are resolved alphabetically. |
| R8 | December 2011 is a partial month (1–9 December). It has no month-on-month figure. Year-on-year is reported for 1–9 December only. |
| R9 | Exact duplicate rows (all eight source columns equal) are kept in revenue and flagged. |
| R10 | Cancellations count in the month they were cancelled, not the month of the original sale. |
| R11 | Country is taken from each transaction, because some customers appear under more than one country. |

## R2: line classes

| Line class | Product codes | In net revenue |
|---|---|---|
| Product | All other codes | Yes, and the only class used in product rankings |
| Delivery | `POST`, `DOT`, `C2` | Yes |
| Gift voucher | Codes starting `GIFT_` | Yes |
| Manual adjustment | `M` | Yes |
| Discount | `D` | Yes, as a deduction |
| Non-sales entry | `AMAZONFEE` (marketplace fee), `BANK CHARGES`, `B` (bad debt), `CRUK` (commission), `S` (samples) | No |

## R3: revenue components

Tests are applied in this order. The first match wins.

| Order | Condition | Revenue component |
|---|---|---|
| 1 | Line class is Non-sales entry | Excluded: non-sales entry |
| 2 | Unit price is zero | Excluded: zero price |
| 3 | Line class is Discount | Discounts |
| 4 | Line class is Manual adjustment | Manual adjustments |
| 5 | Invoice number starts with `C` | Cancelled sales |
| 6 | Anything else | Gross sales |

Discounts and manual adjustments are tested before cancellations on purpose. They often sit on invoices starting with `C`, but they are not necessarily cancelled sales.

## How the components reconcile

| Component | Rows | Amount (GBP) |
|---|---:|---:|
| Gross sales | 529,765 | 10,563,520.523 |
| Cancelled sales | 8,833 | −490,663.710 |
| Discounts | 77 | −5,696.220 |
| Manual adjustments | 566 | −68,671.640 |
| **Net revenue** | **539,241** | **9,998,488.953** |
| Excluded: non-sales entry | 153 | −250,741.019 |
| Excluded: zero price | 2,515 | 0.000 |
| **All source rows** | **541,909** | **9,747,747.934** |

## Transaction revenue is not accounting revenue

Figures here add up the transactions in the export. They do not follow an accounting standard. For example, there is no information on VAT, delivery dates, refunds paid or customer credit, and gift vouchers count when sold rather than when redeemed. Do not use these figures as recognised revenue.
