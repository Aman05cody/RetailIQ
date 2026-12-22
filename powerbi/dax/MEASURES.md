# DAX measure catalog

### Placed Orders
Home: `fact_order` | Folder: 01 Executive | Format: `#,0`

All order statuses at purchase date.

```dax
Placed Orders =
COUNTROWS('fact_order')
```

### Delivered Orders
Home: `fact_order` | Folder: 01 Executive | Format: `#,0`



```dax
Delivered Orders =
CALCULATE([Placed Orders], KEEPFILTERS('fact_order'[is_delivered] = TRUE()))
```

### Canceled Orders
Home: `fact_order` | Folder: 01 Executive | Format: `#,0`



```dax
Canceled Orders =
CALCULATE([Placed Orders], KEEPFILTERS('fact_order'[order_status] = "canceled"))
```

### Unavailable Orders
Home: `fact_order` | Folder: 01 Executive | Format: `#,0`



```dax
Unavailable Orders =
CALCULATE([Placed Orders], KEEPFILTERS('fact_order'[order_status] = "unavailable"))
```

### Delivered Order Share
Home: `fact_order` | Folder: 01 Executive | Format: `0.00%`



```dax
Delivered Order Share =
DIVIDE([Delivered Orders], [Placed Orders])
```

### Cancellation Rate
Home: `fact_order` | Folder: 01 Executive | Format: `0.00%`



```dax
Cancellation Rate =
DIVIDE([Canceled Orders], [Placed Orders])
```

### Merchandise Sales
Home: `fact_order` | Folder: 01 Executive | Format: `"R$" #,0.00`

Gross item price for delivered orders, not accounting revenue or profit. Not product-filterable.

```dax
Merchandise Sales =
DIVIDE(CALCULATE(SUM('fact_order'[merchandise_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE())),100)
```

### Freight Charged
Home: `fact_order` | Folder: 01 Executive | Format: `"R$" #,0.00`



```dax
Freight Charged =
DIVIDE(CALCULATE(SUM('fact_order'[freight_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE())),100)
```

### Customer Payments
Home: `fact_order` | Folder: 01 Executive | Format: `"R$" #,0.00`



```dax
Customer Payments =
DIVIDE(CALCULATE(SUM('fact_order'[payment_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE())),100)
```

### AOV Eligible Orders
Home: `fact_order` | Folder: 01 Executive | Format: `#,0`



```dax
AOV Eligible Orders =
CALCULATE(COUNT('fact_order'[merchandise_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))
```

### Average Order Value
Home: `fact_order` | Folder: 01 Executive | Format: `"R$" #,0.00`



```dax
Average Order Value =
DIVIDE([Merchandise Sales], [AOV Eligible Orders])
```

### Purchasing Customers
Home: `fact_order` | Folder: 03 Customers | Format: `#,0`



```dax
Purchasing Customers =
CALCULATE(DISTINCTCOUNT('fact_order'[customer_unique_id]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))
```

### Repeat Customers
Home: `fact_order` | Folder: 03 Customers | Format: `#,0`



```dax
Repeat Customers =
COUNTROWS(FILTER(VALUES('fact_order'[customer_unique_id]), CALCULATE([Delivered Orders]) >= 2))
```

### Repeat Purchase Rate
Home: `fact_order` | Folder: 03 Customers | Format: `0.00%`

Within selected purchase-date window; not cohort retention.

```dax
Repeat Purchase Rate =
DIVIDE([Repeat Customers], [Purchasing Customers])
```

### New Customers
Home: `fact_order` | Folder: 03 Customers | Format: `#,0`

First observed delivered purchase timestamp, not first-ever.

```dax
New Customers =
CALCULATE(DISTINCTCOUNT('fact_order'[customer_unique_id]), KEEPFILTERS('fact_order'[is_first_purchase] = TRUE()))
```

### Merchandise MoM Growth
Home: `fact_order` | Folder: 02 Trends | Format: `0.00%`

Blank unless both full months are comparable.

```dax
Merchandise MoM Growth =
VAR m = SELECTEDVALUE('dim_date'[month_start])
VAR wholeMonth = NOT ISBLANK(m) && COUNTROWS(VALUES('dim_date'[calendar_date])) = DAY(EOMONTH(m,0))
VAR screened = m >= DATE(2017,1,1) && m <= DATE(2018,8,1)
VAR priorMonth = EDATE(m,-1)
VAR prior = CALCULATE([Merchandise Sales], REMOVEFILTERS('dim_date'), 'dim_date'[month_start] = priorMonth)
RETURN IF(wholeMonth && screened && priorMonth >= DATE(2017,1,1), DIVIDE([Merchandise Sales]-prior,prior))
```

### Merchandise YoY Growth
Home: `fact_order` | Folder: 02 Trends | Format: `0.00%`

Blank unless both full months are comparable.

```dax
Merchandise YoY Growth =
VAR m = SELECTEDVALUE('dim_date'[month_start])
VAR wholeMonth = NOT ISBLANK(m) && COUNTROWS(VALUES('dim_date'[calendar_date])) = DAY(EOMONTH(m,0))
VAR screened = m >= DATE(2017,1,1) && m <= DATE(2018,8,1)
VAR priorMonth = EDATE(m,-12)
VAR prior = CALCULATE([Merchandise Sales], REMOVEFILTERS('dim_date'), 'dim_date'[month_start] = priorMonth)
RETURN IF(wholeMonth && screened && priorMonth >= DATE(2017,1,1), DIVIDE([Merchandise Sales]-prior,prior))
```

### Merchandise 3M Moving Average
Home: `fact_order` | Folder: 02 Trends | Format: `"R$" #,0.00`



```dax
Merchandise 3M Moving Average =
VAR m = SELECTEDVALUE('dim_date'[month_start])
VAR wholeMonth = NOT ISBLANK(m) && COUNTROWS(VALUES('dim_date'[calendar_date])) = DAY(EOMONTH(m,0))
VAR screened = m >= DATE(2017,1,1) && m <= DATE(2018,8,1)
VAR startMonth = EDATE(m,-2)
VAR total = CALCULATE([Merchandise Sales], REMOVEFILTERS('dim_date'), 'dim_date'[month_start] >= startMonth, 'dim_date'[month_start] <= m)
RETURN IF(wholeMonth && screened && startMonth >= DATE(2017,1,1), DIVIDE(COALESCE(total,0),3))
```

### Merchandise Annual YoY Growth
Home: `fact_order` | Folder: 02 Trends | Format: `0.00%`

Blank for this historical dataset because no consecutive comparable full years.

```dax
Merchandise Annual YoY Growth =
VAR y = SELECTEDVALUE('dim_date'[year])
VAR fullCurrent = CALCULATE(DISTINCTCOUNT('dim_date'[month_start]), REMOVEFILTERS('dim_date'), 'dim_date'[year] = y, 'dim_date'[is_comparable_month] = TRUE())
VAR fullPrior = CALCULATE(DISTINCTCOUNT('dim_date'[month_start]), REMOVEFILTERS('dim_date'), 'dim_date'[year] = y-1, 'dim_date'[is_comparable_month] = TRUE())
VAR prior = CALCULATE([Merchandise Sales], REMOVEFILTERS('dim_date'), 'dim_date'[year] = y-1)
RETURN IF(NOT ISBLANK(y) && fullCurrent = 12 && fullPrior = 12 && COUNTROWS(VALUES('dim_date'[calendar_date])) = DATEDIFF(DATE(y,1,1),DATE(y+1,1,1),DAY), DIVIDE([Merchandise Sales]-prior,prior))
```

### On Time Eligible Orders
Home: `fact_order` | Folder: 04 Logistics | Format: `#,0`



```dax
On Time Eligible Orders =
CALCULATE(COUNTROWS('fact_order'), KEEPFILTERS('fact_order'[is_delivered] = TRUE()), KEEPFILTERS(NOT ISBLANK('fact_order'[on_time])))
```

### On Time Orders
Home: `fact_order` | Folder: 04 Logistics | Format: `#,0`



```dax
On Time Orders =
CALCULATE([Delivered Orders], KEEPFILTERS('fact_order'[on_time] = TRUE()))
```

### Late Orders
Home: `fact_order` | Folder: 04 Logistics | Format: `#,0`



```dax
Late Orders =
CALCULATE([Delivered Orders], KEEPFILTERS('fact_order'[on_time] == FALSE()))
```

### On Time Delivery Rate
Home: `fact_order` | Folder: 04 Logistics | Format: `0.00%`



```dax
On Time Delivery Rate =
DIVIDE([On Time Orders], [On Time Eligible Orders])
```

### Delivery Duration Eligible Orders
Home: `fact_order` | Folder: 04 Logistics | Format: `#,0`



```dax
Delivery Duration Eligible Orders =
CALCULATE(COUNT('fact_order'[delivery_days]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))
```

### Average Delivery Days
Home: `fact_order` | Folder: 04 Logistics | Format: `0.00`



```dax
Average Delivery Days =
CALCULATE(AVERAGE('fact_order'[delivery_days]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))
```

### Reviewed Orders
Home: `fact_order` | Folder: 04 Logistics | Format: `#,0`



```dax
Reviewed Orders =
CALCULATE(COUNT('fact_order'[review_score]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))
```

### Average Review Score
Home: `fact_order` | Folder: 04 Logistics | Format: `0.00`



```dax
Average Review Score =
CALCULATE(AVERAGE('fact_order'[review_score]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))
```

### Low Review Orders
Home: `fact_order` | Folder: 04 Logistics | Format: `#,0`



```dax
Low Review Orders =
CALCULATE([Reviewed Orders], KEEPFILTERS('fact_order'[review_score] IN {1,2}))
```

### Low Review Rate
Home: `fact_order` | Folder: 04 Logistics | Format: `0.00%`



```dax
Low Review Rate =
DIVIDE([Low Review Orders], [Reviewed Orders])
```

### Delivered Orders by Delivery Date
Home: `fact_order` | Folder: 04 Logistics | Format: `#,0`



```dax
Delivered Orders by Delivery Date =
CALCULATE([Delivered Orders], USERELATIONSHIP('fact_order'[delivered_date_key], 'dim_date'[date_key]))
```

### Delivered Items
Home: `fact_item` | Folder: 05 Product | Format: `#,0`



```dax
Delivered Items =
CALCULATE(COUNTROWS('fact_item'), KEEPFILTERS('fact_item'[is_delivered] = TRUE()))
```

### Item Merchandise Sales
Home: `fact_item` | Folder: 05 Product | Format: `"R$" #,0.00`

Use with product/category/seller filters.

```dax
Item Merchandise Sales =
DIVIDE(CALCULATE(SUM('fact_item'[price_cents]), KEEPFILTERS('fact_item'[is_delivered] = TRUE())),100)
```

### Item Freight Charged
Home: `fact_item` | Folder: 05 Product | Format: `"R$" #,0.00`



```dax
Item Freight Charged =
DIVIDE(CALCULATE(SUM('fact_item'[freight_value_cents]), KEEPFILTERS('fact_item'[is_delivered] = TRUE())),100)
```

### Item Distinct Orders
Home: `fact_item` | Folder: 05 Product | Format: `#,0`



```dax
Item Distinct Orders =
CALCULATE(DISTINCTCOUNT('fact_item'[order_id]), KEEPFILTERS('fact_item'[is_delivered] = TRUE()))
```

### Category Share
Home: `fact_item` | Folder: 05 Product | Format: `0.00%`



```dax
Category Share =
DIVIDE([Item Merchandise Sales], CALCULATE([Item Merchandise Sales], ALLSELECTED('dim_product'[category_name])))
```

### Category Rank
Home: `fact_item` | Folder: 05 Product | Format: `#,0`



```dax
Category Rank =
IF(ISINSCOPE('dim_product'[category_name]), RANKX(ALLSELECTED('dim_product'[category_name]), [Item Merchandise Sales],,DESC,Dense))
```

### Category Cumulative Share
Home: `fact_item` | Folder: 05 Product | Format: `0.00%`

Dense tie grouping. Categories have no ties in reference full-scope output.

```dax
Category Cumulative Share =
VAR currentValue = [Item Merchandise Sales]
VAR selectedCategories = ALLSELECTED('dim_product'[category_name])
VAR accumulated = SUMX(FILTER(selectedCategories, CALCULATE([Item Merchandise Sales]) >= currentValue), CALCULATE([Item Merchandise Sales]))
VAR total = CALCULATE([Item Merchandise Sales], selectedCategories)
RETURN IF(ISINSCOPE('dim_product'[category_name]), DIVIDE(accumulated,total))
```

### Delivered Payment Rows
Home: `fact_payment` | Folder: 06 Tender | Format: `#,0`



```dax
Delivered Payment Rows =
CALCULATE(COUNTROWS('fact_payment'), KEEPFILTERS('fact_payment'[is_delivered] = TRUE()))
```

### Tender Value
Home: `fact_payment` | Folder: 06 Tender | Format: `"R$" #,0.00`



```dax
Tender Value =
DIVIDE(CALCULATE(SUM('fact_payment'[payment_value_cents]), KEEPFILTERS('fact_payment'[is_delivered] = TRUE())),100)
```

### Orders Using Method
Home: `fact_payment` | Folder: 06 Tender | Format: `#,0`



```dax
Orders Using Method =
CALCULATE(DISTINCTCOUNT('fact_payment'[order_id]), KEEPFILTERS('fact_payment'[is_delivered] = TRUE()))
```

### Payment Method Share
Home: `fact_payment` | Folder: 06 Tender | Format: `0.00%`



```dax
Payment Method Share =
DIVIDE([Tender Value], CALCULATE([Tender Value], ALLSELECTED('fact_payment'[payment_type])))
```

### RFM Customers
Home: `rfm_snapshot` | Folder: 07 RFM snapshot | Format: `#,0`

Fixed 2018-09-01 snapshot. Disconnected from transactional date/region filters.

```dax
RFM Customers =
COUNTROWS('rfm_snapshot')
```

### RFM Delivered Orders
Home: `rfm_snapshot` | Folder: 07 RFM snapshot | Format: `#,0`

Fixed 2018-09-01 snapshot. Disconnected from transactional date/region filters.

```dax
RFM Delivered Orders =
SUM('rfm_snapshot'[frequency])
```

### RFM Merchandise
Home: `rfm_snapshot` | Folder: 07 RFM snapshot | Format: `"R$" #,0.00`

Fixed 2018-09-01 snapshot. Disconnected from transactional date/region filters.

```dax
RFM Merchandise =
DIVIDE(SUM('rfm_snapshot'[monetary_cents]),100)
```

### RFM Mean Recency
Home: `rfm_snapshot` | Folder: 07 RFM snapshot | Format: `0.00`

Fixed 2018-09-01 snapshot. Disconnected from transactional date/region filters.

```dax
RFM Mean Recency =
AVERAGE('rfm_snapshot'[recency_days])
```

### Cohort Eligible Customers
Home: `cohort_retention` | Folder: 08 Cohort retention | Format: `#,0`

Single offset only; weighted over comparable observed cohorts.

```dax
Cohort Eligible Customers =
IF(HASONEVALUE('cohort_retention'[offset_month]), CALCULATE(SUM('cohort_retention'[cohort_size]), KEEPFILTERS('cohort_retention'[complete_cohort] = TRUE()), KEEPFILTERS('cohort_retention'[observed] = TRUE()), KEEPFILTERS('cohort_retention'[comparable_activity_month] = TRUE())))
```

### Cohort Active Customers
Home: `cohort_retention` | Folder: 08 Cohort retention | Format: `#,0`

Single offset only; weighted over comparable observed cohorts.

```dax
Cohort Active Customers =
IF(HASONEVALUE('cohort_retention'[offset_month]), CALCULATE(SUM('cohort_retention'[active_customers]), KEEPFILTERS('cohort_retention'[complete_cohort] = TRUE()), KEEPFILTERS('cohort_retention'[observed] = TRUE()), KEEPFILTERS('cohort_retention'[comparable_activity_month] = TRUE())))
```

### Cohort Retention Rate
Home: `cohort_retention` | Folder: 08 Cohort retention | Format: `0.00%`

Blank if unavailable or multiple offsets; zero is observed zero.

```dax
Cohort Retention Rate =
DIVIDE([Cohort Active Customers], [Cohort Eligible Customers])
```

### Review Observations
Home: `fact_review` | Folder: 09 Review detail | Format: `#,0`



```dax
Review Observations =
CALCULATE(COUNTROWS('fact_review'), KEEPFILTERS('fact_review'[is_delivered] = TRUE()))
```
