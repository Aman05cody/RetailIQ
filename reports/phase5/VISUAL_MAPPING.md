# Native visual mapping

Canvas 1440 × 900; all positions are x, y, width, height in pixels. Exact field roles and sorting are in powerbi/report_layout.json.

## Executive Overview

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ   /   Executive Overview | textbox | — | transaction | 24, 12, 1392, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 67, 222, 42 |
| Sales | actionButton | Navigate to Sales | transaction | 258, 67, 222, 42 |
| Customers | actionButton | Navigate to Customers | transaction | 492, 67, 222, 42 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 726, 67, 222, 42 |
| Products | actionButton | Navigate to Products | transaction | 960, 67, 222, 42 |
| Logistics | actionButton | Navigate to Logistics | transaction | 1194, 67, 222, 42 |
| Historical performance • all observed purchases • delivered merchandise value in BRL | textbox | — | transaction | 24, 117, 1392, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 24, 155, 344, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 384, 155, 344, 67 |
| Delivered merchandise sales | card | Values: fact_order.Merchandise Sales | transaction | 24, 238, 336, 112 |
| Delivered orders | card | Values: fact_order.Delivered Orders | transaction | 376, 238, 336, 112 |
| Merchandise AOV | card | Values: fact_order.Average Order Value | transaction | 728, 238, 336, 112 |
| Eligible on-time deliveries | card | Values: fact_order.On Time Delivery Rate | transaction | 1080, 238, 336, 112 |
| Merchandise sales by purchase month | lineChart | Category: dim_date.year_month; Y: fact_order.Merchandise Sales; Tooltips: fact_order.Delivered Orders, fact_order.Average Order Value | transaction | 24, 370, 900, 330 |
| Merchandise sales by state | barChart | Category: dim_customer.customer_state; Y: fact_order.Merchandise Sales; Tooltips: fact_order.Delivered Orders, fact_order.On Time Delivery Rate | transaction | 940, 370, 476, 330 |
| Operational KPI summary | tableEx | Values: fact_order.Placed Orders, fact_order.Purchasing Customers, fact_order.Repeat Purchase Rate, fact_order.Cancellation Rate, fact_order.Average Delivery Days, fact_order.Average Review Score | transaction | 24, 716, 1392, 154 |

## Sales and Revenue Analytics

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ   /   Sales and Revenue Analytics | textbox | — | transaction | 24, 12, 1392, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 67, 222, 42 |
| Sales | actionButton | Navigate to Sales | transaction | 258, 67, 222, 42 |
| Customers | actionButton | Navigate to Customers | transaction | 492, 67, 222, 42 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 726, 67, 222, 42 |
| Products | actionButton | Navigate to Products | transaction | 960, 67, 222, 42 |
| Logistics | actionButton | Navigate to Logistics | transaction | 1194, 67, 222, 42 |
| Merchandise and tender are distinct • growth only for comparable whole months | textbox | — | transaction | 24, 117, 1392, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 24, 155, 344, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 384, 155, 344, 67 |
| Merchandise sales | card | Values: fact_order.Merchandise Sales | transaction | 24, 238, 336, 112 |
| Freight charged | card | Values: fact_order.Freight Charged | transaction | 376, 238, 336, 112 |
| Customer payments | card | Values: fact_order.Customer Payments | transaction | 728, 238, 336, 112 |
| Merchandise AOV | card | Values: fact_order.Average Order Value | transaction | 1080, 238, 336, 112 |
| Comparable monthly sales and 3-month moving average | lineChart | Category: dim_date.year_month; Y: fact_order.Merchandise Sales, fact_order.Merchandise 3M Moving Average; Tooltips: fact_order.Delivered Orders, fact_order.Average Order Value | transaction | 24, 370, 900, 295 |
| Tender value by payment method | barChart | Category: fact_payment.payment_type; Y: fact_payment.Tender Value; Tooltips: fact_payment.Orders Using Method, fact_payment.Payment Method Share | transaction | 940, 370, 476, 295 |
| Comparable monthly growth (MoM / YoY) | lineChart | Category: dim_date.year_month; Y: fact_order.Merchandise MoM Growth, fact_order.Merchandise YoY Growth | transaction | 24, 681, 900, 189 |
| Tender breakdown | tableEx | Values: fact_payment.payment_type, fact_payment.Tender Value, fact_payment.Payment Method Share | transaction | 940, 681, 476, 189 |

## Customer Intelligence and RFM

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ   /   Customer Intelligence and RFM | textbox | — | transaction | 24, 12, 1392, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 67, 222, 42 |
| Sales | actionButton | Navigate to Sales | transaction | 258, 67, 222, 42 |
| Customers | actionButton | Navigate to Customers | transaction | 492, 67, 222, 42 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 726, 67, 222, 42 |
| Products | actionButton | Navigate to Products | transaction | 960, 67, 222, 42 |
| Logistics | actionButton | Navigate to Logistics | transaction | 1194, 67, 222, 42 |
| Transactional KPIs follow purchase/state filters • RFM snapshot fixed at 01 Sep 2018 | textbox | — | transaction | 24, 117, 1392, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 24, 155, 344, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 384, 155, 344, 67 |
| RFM segment (snapshot only) | slicer | Values: rfm_snapshot.segment | transaction | 744, 155, 328, 67 |
| Purchasing customers | card | Values: fact_order.Purchasing Customers | transaction | 24, 238, 336, 112 |
| Repeat customers | card | Values: fact_order.Repeat Customers | transaction | 376, 238, 336, 112 |
| Repeat purchase rate | card | Values: fact_order.Repeat Purchase Rate | transaction | 728, 238, 336, 112 |
| New observed customers | card | Values: fact_order.New Customers | transaction | 1080, 238, 336, 112 |
| New customers by purchase month | lineChart | Category: dim_date.year_month; Y: fact_order.New Customers; Tooltips: fact_order.Purchasing Customers, fact_order.Repeat Customers | transaction | 24, 370, 796, 300 |
| RFM customers by segment (fixed snapshot) | barChart | Category: rfm_snapshot.segment; Y: rfm_snapshot.RFM Customers; Tooltips: rfm_snapshot.RFM Mean Recency, rfm_snapshot.RFM Merchandise | transaction | 836, 370, 580, 300 |
| RFM snapshot detail — not filtered by transaction date or state | tableEx | Values: rfm_snapshot.segment, rfm_snapshot.RFM Customers, rfm_snapshot.RFM Delivered Orders, rfm_snapshot.RFM Merchandise, rfm_snapshot.RFM Mean Recency | transaction | 24, 686, 1392, 184 |

## Cohort Retention

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ   /   Cohort Retention | textbox | — | cohort | 24, 12, 1392, 48 |
| Executive | actionButton | Navigate to Executive | cohort | 24, 67, 222, 42 |
| Sales | actionButton | Navigate to Sales | cohort | 258, 67, 222, 42 |
| Customers | actionButton | Navigate to Customers | cohort | 492, 67, 222, 42 |
| Cohorts | actionButton | Navigate to Cohorts | cohort | 726, 67, 222, 42 |
| Products | actionButton | Navigate to Products | cohort | 960, 67, 222, 42 |
| Logistics | actionButton | Navigate to Logistics | cohort | 1194, 67, 222, 42 |
| Weighted repeat purchase retention • comparable acquisition cohorts • blank = unobserved | textbox | — | cohort | 24, 117, 1392, 35 |
| First observed purchase month | slicer | Values: cohort_retention.first_month | cohort | 24, 155, 344, 67 |
| Months since first purchase | slicer | Values: cohort_retention.offset_month | cohort | 384, 155, 344, 67 |
| Select one offset for the three KPI cards. Month zero is 100% by definition. | textbox | — | cohort | 744, 166, 672, 50 |
| Eligible original cohort customers | card | Values: cohort_retention.Cohort Eligible Customers | cohort | 24, 238, 336, 112 |
| Active cohort customers | card | Values: cohort_retention.Cohort Active Customers | cohort | 376, 238, 336, 112 |
| Weighted cohort retention | card | Values: cohort_retention.Cohort Retention Rate | cohort | 728, 238, 336, 112 |
| Retention matrix by acquisition month × month offset | pivotTable | Rows: cohort_retention.first_month; Columns: cohort_retention.offset_month; Values: cohort_retention.Cohort Retention Rate | cohort | 24, 370, 900, 500 |
| Weighted retention curve (months 1–12) | lineChart | Category: cohort_retention.offset_month; Y: cohort_retention.Cohort Retention Rate; Tooltips: cohort_retention.Cohort Active Customers, cohort_retention.Cohort Eligible Customers | cohort | 940, 370, 476, 300 |
| Cohorts must be observed long enough to reach the offset. Different denominators at each offset; do not add percentages across months. | textbox | — | cohort | 940, 686, 476, 120 |

## Product and Category Analytics

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ   /   Product and Category Analytics | textbox | — | transaction | 24, 12, 1392, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 67, 222, 42 |
| Sales | actionButton | Navigate to Sales | transaction | 258, 67, 222, 42 |
| Customers | actionButton | Navigate to Customers | transaction | 492, 67, 222, 42 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 726, 67, 222, 42 |
| Products | actionButton | Navigate to Products | transaction | 960, 67, 222, 42 |
| Logistics | actionButton | Navigate to Logistics | transaction | 1194, 67, 222, 42 |
| Delivered item-grain sales • category and seller filters apply to item measures | textbox | — | transaction | 24, 117, 1392, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 24, 155, 344, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 384, 155, 344, 67 |
| Product category | slicer | Values: dim_product.category_name | transaction | 744, 155, 328, 67 |
| Delivered items | card | Values: fact_item.Delivered Items | transaction | 24, 238, 336, 112 |
| Item merchandise sales | card | Values: fact_item.Item Merchandise Sales | transaction | 376, 238, 336, 112 |
| Item freight charged | card | Values: fact_item.Item Freight Charged | transaction | 728, 238, 336, 112 |
| Distinct item orders | card | Values: fact_item.Item Distinct Orders | transaction | 1080, 238, 336, 112 |
| Categories ranked by merchandise sales | barChart | Category: dim_product.category_name; Y: fact_item.Item Merchandise Sales; Tooltips: fact_item.Item Distinct Orders, fact_item.Category Share, fact_item.Category Cumulative Share | transaction | 24, 370, 850, 500 |
| Category rank and cumulative sales share | tableEx | Values: dim_product.category_name, fact_item.Item Merchandise Sales, fact_item.Category Rank, fact_item.Category Share, fact_item.Category Cumulative Share | transaction | 890, 370, 526, 500 |

## Logistics and Customer Satisfaction

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ   /   Logistics and Customer Satisfaction | textbox | — | transaction | 24, 12, 1392, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 67, 222, 42 |
| Sales | actionButton | Navigate to Sales | transaction | 258, 67, 222, 42 |
| Customers | actionButton | Navigate to Customers | transaction | 492, 67, 222, 42 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 726, 67, 222, 42 |
| Products | actionButton | Navigate to Products | transaction | 960, 67, 222, 42 |
| Logistics | actionButton | Navigate to Logistics | transaction | 1194, 67, 222, 42 |
| Delivered order-grain metrics • review association does not imply causation | textbox | — | transaction | 24, 117, 1392, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 24, 155, 344, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 384, 155, 344, 67 |
| On-time delivery rate | card | Values: fact_order.On Time Delivery Rate | transaction | 24, 238, 336, 112 |
| Late delivered orders | card | Values: fact_order.Late Orders | transaction | 376, 238, 336, 112 |
| Mean delivery days | card | Values: fact_order.Average Delivery Days | transaction | 728, 238, 336, 112 |
| Mean review score | card | Values: fact_order.Average Review Score | transaction | 1080, 238, 336, 112 |
| Review score by delivery group | columnChart | Category: fact_order.delivery_group; Y: fact_order.Average Review Score; Tooltips: fact_order.Reviewed Orders, fact_order.Low Review Rate | transaction | 24, 370, 690, 300 |
| Mean delivery duration by group | columnChart | Category: fact_order.delivery_group; Y: fact_order.Average Delivery Days; Tooltips: fact_order.Delivery Duration Eligible Orders, fact_order.Delivered Orders | transaction | 730, 370, 686, 300 |
| Delivery and satisfaction by customer state | tableEx | Values: dim_customer.customer_state, fact_order.Delivered Orders, fact_order.On Time Delivery Rate, fact_order.Average Delivery Days, fact_order.Average Review Score, fact_order.Low Review Rate | transaction | 24, 686, 1392, 184 |

## Category Detail (hidden drill-through)

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ   /   Category Detail | textbox | — | detail | 24, 12, 1392, 48 |
| Back to category analysis | actionButton | Navigate to Back | detail | 24, 67, 260, 42 |
| Drillthrough from the Products category visual • delivered item grain | textbox | — | detail | 24, 117, 1392, 35 |
| Purchase month | slicer | Values: dim_date.year_month | detail | 24, 155, 344, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | detail | 384, 155, 344, 67 |
| Item merchandise sales | card | Values: fact_item.Item Merchandise Sales | detail | 24, 238, 336, 112 |
| Delivered items | card | Values: fact_item.Delivered Items | detail | 376, 238, 336, 112 |
| Distinct item orders | card | Values: fact_item.Item Distinct Orders | detail | 728, 238, 336, 112 |
| Selected category sales by month | lineChart | Category: dim_date.year_month; Y: fact_item.Item Merchandise Sales | detail | 24, 370, 1392, 245 |
| Product detail | tableEx | Values: dim_product.product_id, dim_product.category_name, fact_item.Delivered Items, fact_item.Item Merchandise Sales, fact_item.Item Distinct Orders | detail | 24, 631, 1392, 239 |
