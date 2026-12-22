# Redesigned native visual mapping

Canvas 1440 × 900; all positions are x, y, width, height. Exact roles and sort in powerbi/report_layout.json.

## Executive Overview

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ. | textbox | — | transaction | 24, 23, 192, 44 |
| Marketplace analytics | textbox | — | transaction | 24, 70, 192, 26 |
| REPORTS | textbox | — | transaction | 24, 118, 192, 24 |
| Executive Overview | textbox | — | transaction | 240, 23, 1176, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 152, 192, 43 |
| Sales | actionButton | Navigate to Sales | transaction | 24, 205, 192, 43 |
| Customers | actionButton | Navigate to Customers | transaction | 24, 258, 192, 43 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 24, 311, 192, 43 |
| Products | actionButton | Navigate to Products | transaction | 24, 364, 192, 43 |
| Logistics | actionButton | Navigate to Logistics | transaction | 24, 417, 192, 43 |
| Olist Marketplace / Brazil / 2016–2018 / Historical dataset | textbox | — | transaction | 24, 742, 192, 90 |
| Historical performance • all observed purchases • delivered merchandise value in BRL | textbox | — | transaction | 240, 81, 1176, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 240, 131, 291, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 544, 131, 291, 67 |
| Delivered merchandise sales | card | Values: fact_order.Merchandise Sales | transaction | 240, 214, 284, 112 |
| Delivered orders | card | Values: fact_order.Delivered Orders | transaction | 537, 214, 284, 112 |
| Merchandise AOV | card | Values: fact_order.Average Order Value | transaction | 835, 214, 284, 112 |
| Eligible on-time deliveries | card | Values: fact_order.On Time Delivery Rate | transaction | 1132, 214, 284, 112 |
| Merchandise sales by purchase month | lineChart | Category: dim_date.year_month; Y: fact_order.Merchandise Sales; Tooltips: fact_order.Delivered Orders, fact_order.Average Order Value | transaction | 240, 346, 760, 330 |
| Merchandise sales by state | barChart | Category: dim_customer.customer_state; Y: fact_order.Merchandise Sales; Tooltips: fact_order.Delivered Orders, fact_order.On Time Delivery Rate | transaction | 1014, 346, 402, 330 |
| Operational KPI summary | tableEx | Values: fact_order.Placed Orders, fact_order.Purchasing Customers, fact_order.Repeat Purchase Rate, fact_order.Cancellation Rate, fact_order.Average Delivery Days, fact_order.Average Review Score | transaction | 240, 692, 1176, 154 |

## Sales and Revenue Analytics

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ. | textbox | — | transaction | 24, 23, 192, 44 |
| Marketplace analytics | textbox | — | transaction | 24, 70, 192, 26 |
| REPORTS | textbox | — | transaction | 24, 118, 192, 24 |
| Sales and Revenue Analytics | textbox | — | transaction | 240, 23, 1176, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 152, 192, 43 |
| Sales | actionButton | Navigate to Sales | transaction | 24, 205, 192, 43 |
| Customers | actionButton | Navigate to Customers | transaction | 24, 258, 192, 43 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 24, 311, 192, 43 |
| Products | actionButton | Navigate to Products | transaction | 24, 364, 192, 43 |
| Logistics | actionButton | Navigate to Logistics | transaction | 24, 417, 192, 43 |
| Olist Marketplace / Brazil / 2016–2018 / Historical dataset | textbox | — | transaction | 24, 742, 192, 90 |
| Merchandise and tender are distinct • growth only for comparable whole months | textbox | — | transaction | 240, 81, 1176, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 240, 131, 291, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 544, 131, 291, 67 |
| Merchandise sales | card | Values: fact_order.Merchandise Sales | transaction | 240, 214, 284, 112 |
| Freight charged | card | Values: fact_order.Freight Charged | transaction | 537, 214, 284, 112 |
| Customer payments | card | Values: fact_order.Customer Payments | transaction | 835, 214, 284, 112 |
| Merchandise AOV | card | Values: fact_order.Average Order Value | transaction | 1132, 214, 284, 112 |
| Comparable monthly sales and 3-month moving average | lineChart | Category: dim_date.year_month; Y: fact_order.Merchandise Sales, fact_order.Merchandise 3M Moving Average; Tooltips: fact_order.Delivered Orders, fact_order.Average Order Value | transaction | 240, 346, 760, 295 |
| Tender value by payment method | barChart | Category: fact_payment.payment_type; Y: fact_payment.Tender Value; Tooltips: fact_payment.Orders Using Method, fact_payment.Payment Method Share | transaction | 1014, 346, 402, 295 |
| Comparable monthly growth (MoM / YoY) | lineChart | Category: dim_date.year_month; Y: fact_order.Merchandise MoM Growth, fact_order.Merchandise YoY Growth | transaction | 240, 657, 760, 189 |
| Tender breakdown | tableEx | Values: fact_payment.payment_type, fact_payment.Tender Value, fact_payment.Payment Method Share | transaction | 1014, 657, 402, 189 |

## Customer Intelligence and RFM

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ. | textbox | — | transaction | 24, 23, 192, 44 |
| Marketplace analytics | textbox | — | transaction | 24, 70, 192, 26 |
| REPORTS | textbox | — | transaction | 24, 118, 192, 24 |
| Customer Intelligence and RFM | textbox | — | transaction | 240, 23, 1176, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 152, 192, 43 |
| Sales | actionButton | Navigate to Sales | transaction | 24, 205, 192, 43 |
| Customers | actionButton | Navigate to Customers | transaction | 24, 258, 192, 43 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 24, 311, 192, 43 |
| Products | actionButton | Navigate to Products | transaction | 24, 364, 192, 43 |
| Logistics | actionButton | Navigate to Logistics | transaction | 24, 417, 192, 43 |
| Olist Marketplace / Brazil / 2016–2018 / Historical dataset | textbox | — | transaction | 24, 742, 192, 90 |
| Transactional KPIs follow purchase/state filters • RFM snapshot fixed at 01 Sep 2018 | textbox | — | transaction | 240, 81, 1176, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 240, 131, 291, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 544, 131, 291, 67 |
| RFM segment (snapshot only) | slicer | Values: rfm_snapshot.segment | transaction | 848, 131, 277, 67 |
| Purchasing customers | card | Values: fact_order.Purchasing Customers | transaction | 240, 214, 284, 112 |
| Repeat customers | card | Values: fact_order.Repeat Customers | transaction | 537, 214, 284, 112 |
| Repeat purchase rate | card | Values: fact_order.Repeat Purchase Rate | transaction | 835, 214, 284, 112 |
| New observed customers | card | Values: fact_order.New Customers | transaction | 1132, 214, 284, 112 |
| New customers by purchase month | lineChart | Category: dim_date.year_month; Y: fact_order.New Customers; Tooltips: fact_order.Purchasing Customers, fact_order.Repeat Customers | transaction | 240, 346, 672, 300 |
| RFM customers by segment (fixed snapshot) | barChart | Category: rfm_snapshot.segment; Y: rfm_snapshot.RFM Customers; Tooltips: rfm_snapshot.RFM Mean Recency, rfm_snapshot.RFM Merchandise | transaction | 926, 346, 490, 300 |
| RFM snapshot detail — not filtered by transaction date or state | tableEx | Values: rfm_snapshot.segment, rfm_snapshot.RFM Customers, rfm_snapshot.RFM Delivered Orders, rfm_snapshot.RFM Merchandise, rfm_snapshot.RFM Mean Recency | transaction | 240, 662, 1176, 184 |

## Cohort Retention

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ. | textbox | — | cohort | 24, 23, 192, 44 |
| Marketplace analytics | textbox | — | cohort | 24, 70, 192, 26 |
| REPORTS | textbox | — | cohort | 24, 118, 192, 24 |
| Cohort Retention | textbox | — | cohort | 240, 23, 1176, 48 |
| Executive | actionButton | Navigate to Executive | cohort | 24, 152, 192, 43 |
| Sales | actionButton | Navigate to Sales | cohort | 24, 205, 192, 43 |
| Customers | actionButton | Navigate to Customers | cohort | 24, 258, 192, 43 |
| Cohorts | actionButton | Navigate to Cohorts | cohort | 24, 311, 192, 43 |
| Products | actionButton | Navigate to Products | cohort | 24, 364, 192, 43 |
| Logistics | actionButton | Navigate to Logistics | cohort | 24, 417, 192, 43 |
| Olist Marketplace / Brazil / 2016–2018 / Historical dataset | textbox | — | cohort | 24, 742, 192, 90 |
| Weighted repeat purchase retention • comparable acquisition cohorts • blank = unobserved | textbox | — | cohort | 240, 81, 1176, 35 |
| First observed purchase month | slicer | Values: cohort_retention.first_month | cohort | 240, 131, 291, 67 |
| Months since first purchase | slicer | Values: cohort_retention.offset_month | cohort | 544, 131, 291, 67 |
| Select one offset for the three KPI cards. Month zero is 100% by definition. | textbox | — | cohort | 848, 142, 568, 50 |
| Eligible original cohort customers | card | Values: cohort_retention.Cohort Eligible Customers | cohort | 240, 214, 284, 112 |
| Active cohort customers | card | Values: cohort_retention.Cohort Active Customers | cohort | 537, 214, 284, 112 |
| Weighted cohort retention | card | Values: cohort_retention.Cohort Retention Rate | cohort | 835, 214, 284, 112 |
| Retention matrix by acquisition month × month offset | pivotTable | Rows: cohort_retention.first_month; Columns: cohort_retention.offset_month; Values: cohort_retention.Cohort Retention Rate | cohort | 240, 346, 760, 500 |
| Weighted retention curve (months 1–12) | lineChart | Category: cohort_retention.offset_month; Y: cohort_retention.Cohort Retention Rate; Tooltips: cohort_retention.Cohort Active Customers, cohort_retention.Cohort Eligible Customers | cohort | 1014, 346, 402, 300 |
| Cohorts must be observed long enough to reach the offset. Different denominators at each offset; do not add percentages across months. | textbox | — | cohort | 1014, 662, 402, 120 |

## Product and Category Analytics

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ. | textbox | — | transaction | 24, 23, 192, 44 |
| Marketplace analytics | textbox | — | transaction | 24, 70, 192, 26 |
| REPORTS | textbox | — | transaction | 24, 118, 192, 24 |
| Product and Category Analytics | textbox | — | transaction | 240, 23, 1176, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 152, 192, 43 |
| Sales | actionButton | Navigate to Sales | transaction | 24, 205, 192, 43 |
| Customers | actionButton | Navigate to Customers | transaction | 24, 258, 192, 43 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 24, 311, 192, 43 |
| Products | actionButton | Navigate to Products | transaction | 24, 364, 192, 43 |
| Logistics | actionButton | Navigate to Logistics | transaction | 24, 417, 192, 43 |
| Olist Marketplace / Brazil / 2016–2018 / Historical dataset | textbox | — | transaction | 24, 742, 192, 90 |
| Delivered item-grain sales • category and seller filters apply to item measures | textbox | — | transaction | 240, 81, 1176, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 240, 131, 291, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 544, 131, 291, 67 |
| Product category | slicer | Values: dim_product.category_name | transaction | 848, 131, 277, 67 |
| Delivered items | card | Values: fact_item.Delivered Items | transaction | 240, 214, 284, 112 |
| Item merchandise sales | card | Values: fact_item.Item Merchandise Sales | transaction | 537, 214, 284, 112 |
| Item freight charged | card | Values: fact_item.Item Freight Charged | transaction | 835, 214, 284, 112 |
| Distinct item orders | card | Values: fact_item.Item Distinct Orders | transaction | 1132, 214, 284, 112 |
| Categories ranked by merchandise sales | barChart | Category: dim_product.category_name; Y: fact_item.Item Merchandise Sales; Tooltips: fact_item.Item Distinct Orders, fact_item.Category Share, fact_item.Category Cumulative Share | transaction | 240, 346, 718, 500 |
| Category rank and cumulative sales share | tableEx | Values: dim_product.category_name, fact_item.Item Merchandise Sales, fact_item.Category Rank, fact_item.Category Share, fact_item.Category Cumulative Share | transaction | 972, 346, 444, 500 |

## Logistics and Customer Satisfaction

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ. | textbox | — | transaction | 24, 23, 192, 44 |
| Marketplace analytics | textbox | — | transaction | 24, 70, 192, 26 |
| REPORTS | textbox | — | transaction | 24, 118, 192, 24 |
| Logistics and Customer Satisfaction | textbox | — | transaction | 240, 23, 1176, 48 |
| Executive | actionButton | Navigate to Executive | transaction | 24, 152, 192, 43 |
| Sales | actionButton | Navigate to Sales | transaction | 24, 205, 192, 43 |
| Customers | actionButton | Navigate to Customers | transaction | 24, 258, 192, 43 |
| Cohorts | actionButton | Navigate to Cohorts | transaction | 24, 311, 192, 43 |
| Products | actionButton | Navigate to Products | transaction | 24, 364, 192, 43 |
| Logistics | actionButton | Navigate to Logistics | transaction | 24, 417, 192, 43 |
| Olist Marketplace / Brazil / 2016–2018 / Historical dataset | textbox | — | transaction | 24, 742, 192, 90 |
| Delivered order-grain metrics • review association does not imply causation | textbox | — | transaction | 240, 81, 1176, 35 |
| Purchase month | slicer | Values: dim_date.year_month | transaction | 240, 131, 291, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | transaction | 544, 131, 291, 67 |
| On-time delivery rate | card | Values: fact_order.On Time Delivery Rate | transaction | 240, 214, 284, 112 |
| Late delivered orders | card | Values: fact_order.Late Orders | transaction | 537, 214, 284, 112 |
| Mean delivery days | card | Values: fact_order.Average Delivery Days | transaction | 835, 214, 284, 112 |
| Mean review score | card | Values: fact_order.Average Review Score | transaction | 1132, 214, 284, 112 |
| Review score by delivery group | columnChart | Category: fact_order.delivery_group; Y: fact_order.Average Review Score; Tooltips: fact_order.Reviewed Orders, fact_order.Low Review Rate | transaction | 240, 346, 583, 300 |
| Mean delivery duration by group | columnChart | Category: fact_order.delivery_group; Y: fact_order.Average Delivery Days; Tooltips: fact_order.Delivery Duration Eligible Orders, fact_order.Delivered Orders | transaction | 836, 346, 580, 300 |
| Delivery and satisfaction by customer state | tableEx | Values: dim_customer.customer_state, fact_order.Delivered Orders, fact_order.On Time Delivery Rate, fact_order.Average Delivery Days, fact_order.Average Review Score, fact_order.Low Review Rate | transaction | 240, 662, 1176, 184 |

## Category Detail (hidden drill-through)

| Visual / title | Type | Roles / fields | Scope | x, y, w, h |
|---|---|---|---|---|
| RetailIQ. | textbox | — | detail | 24, 23, 192, 44 |
| Marketplace analytics | textbox | — | detail | 24, 70, 192, 26 |
| REPORTS | textbox | — | detail | 24, 118, 192, 24 |
| Category Detail | textbox | — | detail | 240, 23, 1176, 48 |
| Back to products | actionButton | Navigate to Back | detail | 24, 152, 192, 43 |
| Olist Marketplace / Brazil / 2016–2018 / Historical dataset | textbox | — | detail | 24, 742, 192, 90 |
| Drillthrough from the Products category visual • delivered item grain | textbox | — | detail | 240, 81, 1176, 35 |
| Purchase month | slicer | Values: dim_date.year_month | detail | 240, 131, 291, 67 |
| Customer state | slicer | Values: dim_customer.customer_state | detail | 544, 131, 291, 67 |
| Item merchandise sales | card | Values: fact_item.Item Merchandise Sales | detail | 240, 214, 284, 112 |
| Delivered items | card | Values: fact_item.Delivered Items | detail | 537, 214, 284, 112 |
| Distinct item orders | card | Values: fact_item.Item Distinct Orders | detail | 835, 214, 284, 112 |
| Selected category sales by month | lineChart | Category: dim_date.year_month; Y: fact_item.Item Merchandise Sales | detail | 240, 346, 1176, 245 |
| Product detail | tableEx | Values: dim_product.product_id, dim_product.category_name, fact_item.Delivered Items, fact_item.Item Merchandise Sales, fact_item.Item Distinct Orders | detail | 240, 607, 1176, 239 |
