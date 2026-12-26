# Findings and recommendations

All figures are transaction revenue in GBP for 1 December 2010 to 9 December 2011. "Net revenue" follows the [business rules](business_rules.md). The dataset describes one retailer in 2010–2011, so these findings say nothing about today's market.

## Findings

**1. Sales peak in autumn.** September to November 2011 brought in £3.60 million, 36% of net revenue. November was the largest month at £1.48 million, up 36.0% on October. The source covers only one autumn, so it cannot show whether this repeats every year.

**2. Early December grew year on year.** Net revenue for 1–9 December rose 11.3%, from £416,877 to £464,176, while orders fell from 830 to 818. This is nine days, not evidence of annual growth.

**3. Revenue depends on relatively few customers.** The top 10% of identified customers bring in 60% of identified net revenue, and the top 10 customers bring in 17%. Of 4,334 active customers, 65.5% placed at least two orders.

**4. Some international markets are really one customer.** International sales are 15.6% of net revenue. The Netherlands ranks first at £284,662, but 98% of it comes from a single customer. The same is true of 90% of Australia's revenue, and one of only three identified customers in EIRE accounts for 50%. Germany (94 active customers) and France (87) are much broader.

**5. Two orders account for half of cancelled sales.** Cancelled sales are 4.6% of gross sales. Without two very large orders that were reversed within 16 minutes, the rate would be 2.4%.

**6. Product revenue is spread widely.** The top 10 products bring in 8.2% of net product revenue across 3,813 product codes. The Regency Cakestand 3 Tier leads with £164,762.

**7. One in six pounds cannot be linked to a customer.** Rows without a customer ID carry £1.69 million, 16.9% of net revenue.

## Recommendations

| Recommendation | Based on |
|---|---|
| Plan stock and staffing for a September to November peak, and confirm the pattern with more years of data first | Finding 1 |
| Give the largest accounts named owners and track their orders monthly | Findings 3 and 4 |
| Report customer counts next to country revenue, and treat the Netherlands and Australia as key accounts rather than markets | Finding 4 |
| Add a confirmation step for unusually large order quantities | Finding 5 |
| Require a customer ID at order entry, or record why it is missing | Finding 7 |
| Record reversals against the original product instead of a manual line | [Data quality](data_quality.md#a-product-reversed-through-a-manual-line) |
| Export a line number and a link from each cancellation to its original invoice | [Data quality](data_quality.md) |
