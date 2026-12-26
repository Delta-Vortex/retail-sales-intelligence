# DAX measures

All measures are in the `_Measures` table. This list matches `powerbi/RetailSalesIntelligence.SemanticModel/definition/tables/_Measures.tmdl`.

## How time comparisons work

- **Month-on-month** uses `PREVIOUSMONTH` and only returns a value when exactly one complete month is in context. December 2011 is therefore blank. So is December 2010, which has no earlier month.
- **Year-on-year** compares 1-9 December 2010 with 1-9 December 2011. It is the only period the source covers twice. These measures ignore the month filter and still respond to market and country.


## Revenue

### Gross Sales

Product, gift voucher and delivery lines on invoices that are not cancellations.

```dax
Gross Sales =
CALCULATE ( SUM ( FactTransactions[LineValue] ), KEEPFILTERS ( FactTransactions[RevenueComponent] = "Gross sales" ) )
```

### Cancelled Sales

Product and delivery lines on cancellation invoices, shown as a positive amount, in the month of cancellation.

```dax
Cancelled Sales =
CALCULATE ( SUM ( FactTransactions[LineValue] ), KEEPFILTERS ( FactTransactions[RevenueComponent] = "Cancelled sales" ) ) * -1
```

### Discounts

Discount lines (code D), shown as a positive amount. Not counted as cancellations.

```dax
Discounts =
CALCULATE ( SUM ( FactTransactions[LineValue] ), KEEPFILTERS ( FactTransactions[RevenueComponent] = "Discounts" ) ) * -1
```

### Manual Adjustments

Net manual lines (code M). Can be positive or negative. Not counted as cancellations.

```dax
Manual Adjustments =
CALCULATE ( SUM ( FactTransactions[LineValue] ), KEEPFILTERS ( FactTransactions[RevenueComponent] = "Manual adjustments" ) )
```

### Net Revenue

Headline KPI. Transaction revenue, not recognised accounting revenue.

```dax
Net Revenue =
[Gross Sales] - [Cancelled Sales] - [Discounts] + [Manual Adjustments]
```

### Net Product Revenue

Net revenue from product lines only. Used for all product rankings.

```dax
Net Product Revenue =
CALCULATE ( [Net Revenue], KEEPFILTERS ( DimProduct[LineClass] = "Product" ) )
```

### Cancelled Product Sales

Cancelled sales from product lines only.

```dax
Cancelled Product Sales =
CALCULATE ( [Cancelled Sales], KEEPFILTERS ( DimProduct[LineClass] = "Product" ) )
```

### Gross Product Sales

Gross sales from product lines only.

```dax
Gross Product Sales =
CALCULATE ( [Gross Sales], KEEPFILTERS ( DimProduct[LineClass] = "Product" ) )
```

### Cancellation Rate

Cancelled sales as a share of gross sales in the same period.

```dax
Cancellation Rate =
DIVIDE ( [Cancelled Sales], [Gross Sales] )
```

### Product Cancellation Rate

Cancelled product sales as a share of gross product sales.

```dax
Product Cancellation Rate =
DIVIDE ( [Cancelled Product Sales], [Gross Product Sales] )
```

## Orders and products

### Orders

Distinct invoices with at least one gross sales line.

```dax
Orders =
CALCULATE ( DISTINCTCOUNT ( FactTransactions[InvoiceNo] ), KEEPFILTERS ( FactTransactions[RevenueComponent] = "Gross sales" ) )
```

### Average Order Value

Gross sales per order.

```dax
Average Order Value =
DIVIDE ( [Gross Sales], [Orders] )
```

### Units Sold

Product units on gross sales lines, before cancellations.

```dax
Units Sold =
CALCULATE (
    SUM ( FactTransactions[Quantity] ),
    KEEPFILTERS ( FactTransactions[RevenueComponent] = "Gross sales" ),
    KEEPFILTERS ( DimProduct[LineClass] = "Product" )
)
```

### Products Sold

Distinct product codes with a gross sale.

```dax
Products Sold =
CALCULATE (
    DISTINCTCOUNT ( FactTransactions[ProductCode] ),
    KEEPFILTERS ( FactTransactions[RevenueComponent] = "Gross sales" ),
    KEEPFILTERS ( DimProduct[LineClass] = "Product" )
)
```

## Customers

### Active Customers

Distinct customer IDs with a gross sale. Rows without an ID are left out.

```dax
Active Customers =
CALCULATE (
    DISTINCTCOUNT ( FactTransactions[CustomerID] ),
    KEEPFILTERS ( FactTransactions[RevenueComponent] = "Gross sales" ),
    KEEPFILTERS ( DimCustomer[CustomerID] <> "Unknown" )
)
```

### Repeat Customers

Identified customers with two or more orders in the selected period.

```dax
Repeat Customers =
COUNTROWS (
    FILTER ( VALUES ( DimCustomer[CustomerID] ), DimCustomer[CustomerID] <> "Unknown" && [Orders] >= 2 )
)
```

### Repeat Customer Rate

Share of active customers with two or more orders.

```dax
Repeat Customer Rate =
DIVIDE ( [Repeat Customers], [Active Customers] )
```

### First-time Customers

Customers whose first purchase in the dataset falls in the period. Overstated early on, because history before December 2010 is not available.

```dax
First-time Customers =
VAR FirstDay = MIN ( DimDate[Date] )
VAR LastDay = MAX ( DimDate[Date] )
RETURN
    CALCULATE (
        [Active Customers],
        KEEPFILTERS ( DimCustomer[FirstPurchaseDate] >= FirstDay && DimCustomer[FirstPurchaseDate] <= LastDay )
    )
```

### Returning Customers

Active customers who first bought in an earlier period of the dataset.

```dax
Returning Customers =
[Active Customers] - [First-time Customers]
```

### Net Revenue Identified

Net revenue on rows with a customer ID.

```dax
Net Revenue Identified =
CALCULATE ( [Net Revenue], KEEPFILTERS ( DimCustomer[CustomerID] <> "Unknown" ) )
```

### Net Revenue Without Customer ID

Net revenue on rows without a customer ID.

```dax
Net Revenue Without Customer ID =
CALCULATE ( [Net Revenue], KEEPFILTERS ( DimCustomer[CustomerID] = "Unknown" ) )
```

### Net Revenue per Customer

Identified net revenue per active customer.

```dax
Net Revenue per Customer =
DIVIDE ( [Net Revenue Identified], [Active Customers] )
```

## Markets

### International Net Revenue

Net revenue outside the United Kingdom, leaving out Unspecified.

```dax
International Net Revenue =
CALCULATE ( [Net Revenue], KEEPFILTERS ( DimCountry[Market] = "International" ) )
```

### International Share

International net revenue as a share of net revenue.

```dax
International Share =
DIVIDE ( [International Net Revenue], [Net Revenue] )
```

### Share of Net Revenue

Share of net revenue across the selected countries.

```dax
Share of Net Revenue =
DIVIDE ( [Net Revenue], CALCULATE ( [Net Revenue], ALLSELECTED ( DimCountry ) ) )
```

## Time comparison

### Net Revenue Previous Month

Net Revenue in the month before the selected month.

```dax
Net Revenue Previous Month =
CALCULATE ( [Net Revenue], PREVIOUSMONTH ( DimDate[Date] ) )
```

### Net Revenue MoM %

Month-on-month change. Blank for December 2011, which is partial, and for December 2010, which has no earlier month.

```dax
Net Revenue MoM % =
VAR IsOneCompleteMonth =
    HASONEVALUE ( DimDate[MonthStart] ) && SELECTEDVALUE ( DimDate[IsCompleteMonth] )
VAR Previous = [Net Revenue Previous Month]
RETURN
    IF ( IsOneCompleteMonth && NOT ISBLANK ( Previous ), DIVIDE ( [Net Revenue] - Previous, Previous ) )
```

### Orders Previous Month

Orders in the month before the selected month.

```dax
Orders Previous Month =
CALCULATE ( [Orders], PREVIOUSMONTH ( DimDate[Date] ) )
```

### Orders MoM %

Month-on-month change. Blank for December 2011, which is partial, and for December 2010, which has no earlier month.

```dax
Orders MoM % =
VAR IsOneCompleteMonth =
    HASONEVALUE ( DimDate[MonthStart] ) && SELECTEDVALUE ( DimDate[IsCompleteMonth] )
VAR Previous = [Orders Previous Month]
RETURN
    IF ( IsOneCompleteMonth && NOT ISBLANK ( Previous ), DIVIDE ( [Orders] - Previous, Previous ) )
```

### Net Revenue 1-9 Dec 2010

Net revenue for 1-9 December 2010. Ignores the month slicer.

```dax
Net Revenue 1-9 Dec 2010 =
CALCULATE (
    [Net Revenue],
    REMOVEFILTERS ( DimDate ),
    DATESBETWEEN ( DimDate[Date], DATE ( 2010, 12, 1 ), DATE ( 2010, 12, 9 ) )
)
```

### Net Revenue 1-9 Dec 2011

Net revenue for 1-9 December 2011. Ignores the month slicer.

```dax
Net Revenue 1-9 Dec 2011 =
CALCULATE (
    [Net Revenue],
    REMOVEFILTERS ( DimDate ),
    DATESBETWEEN ( DimDate[Date], DATE ( 2011, 12, 1 ), DATE ( 2011, 12, 9 ) )
)
```

### Net Revenue 1-9 Dec YoY %

The only like-for-like year-on-year comparison the source supports.

```dax
Net Revenue 1-9 Dec YoY % =
DIVIDE ( [Net Revenue 1-9 Dec 2011] - [Net Revenue 1-9 Dec 2010], [Net Revenue 1-9 Dec 2010] )
```

## Data quality

### Source Rows

Rows loaded from the source.

```dax
Source Rows =
COUNTROWS ( FactTransactions )
```

### Rows Without Customer ID

Rows with no customer ID.

```dax
Rows Without Customer ID =
CALCULATE ( [Source Rows], KEEPFILTERS ( DimCustomer[CustomerID] = "Unknown" ) )
```

### Share of Rows Without Customer ID

Rows with no customer ID as a share of all rows.

```dax
Share of Rows Without Customer ID =
DIVIDE ( [Rows Without Customer ID], [Source Rows] )
```

### Zero-price Rows

Rows with a unit price of zero.

```dax
Zero-price Rows =
CALCULATE ( [Source Rows], KEEPFILTERS ( FactTransactions[UnitPrice] = 0 ) )
```

### Duplicate Copies

Second and later copies of identical rows. Retained in revenue.

```dax
Duplicate Copies =
CALCULATE ( [Source Rows], KEEPFILTERS ( FactTransactions[IsDuplicateCopy] = TRUE () ) )
```

### Net Revenue in Duplicate Copies

How much net revenue would fall if exact copies were removed.

```dax
Net Revenue in Duplicate Copies =
CALCULATE ( [Net Revenue], KEEPFILTERS ( FactTransactions[IsDuplicateCopy] = TRUE () ) )
```

### Line Value

Signed value of all rows, including excluded ones. For auditing only.

```dax
Line Value =
SUM ( FactTransactions[LineValue] )
```

## Card display

### Cancelled Sales (card)

Cancelled Sales, showing zero instead of blank. For cards only.

```dax
Cancelled Sales (card) =
COALESCE ( [Cancelled Sales], 0 )
```

### Discounts (card)

Discounts, showing zero instead of blank. For cards only.

```dax
Discounts (card) =
COALESCE ( [Discounts], 0 )
```

### Manual Adjustments (card)

Manual Adjustments, showing zero instead of blank. For cards only.

```dax
Manual Adjustments (card) =
COALESCE ( [Manual Adjustments], 0 )
```
