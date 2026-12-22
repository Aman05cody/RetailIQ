# Architecture and dimensional model (Phase 2 implemented; standalone validation)
Separate immutable raw intake, deterministic staging, curated dimensional warehouse, query outputs and report model.

## Table grains
| Table | Grain | Main keys / attributes |
|---|---|---|
| dim_date | one calendar date | date_key, year/month/quarter, complete-period flag |
| dim_customer | one order-specific source customer_id | customer_unique_id, state, city, postal prefix; historical order geography |
| dim_product | one product_id | translated category, physical attributes |
| dim_seller | one seller_id | city/state |
| fact_order | one order_id | purchase date, customer, status, delivered/estimated dates, preaggregated item and payment totals, representative review fields |
| fact_item | one (order_id,order_item_id) | purchase date, customer, product, seller, status, price, freight |
| fact_payment | one (order_id,payment_sequential) | purchase date, customer, status, tender type, installments, value |
| fact_review | one validated source review observation | order, score and date; no public free text |
| dim_geography (not implemented; deferred) | one validated postal prefix/location key | deterministic coordinates; never raw multi-row prefix join |

One-to-many dimension-to-fact filters, single direction. Facts share conformed dimensions; do not directly join raw items/payments/reviews. For order-level display, preaggregate each source independently to one row per order before joining. Reconcile aggregated sums before and after. Keep customer acquisition keyed on customer_unique_id, not customer_id. Product filters apply to item measures; do not imply product-level payment allocation or order/retention metrics unless explicitly implemented and validated. Purchase date is the default active relationship; other date roles are explicit.

Use exact bigint BRL minor units in PostgreSQL; divide by 100 for BRL reporting. Zero-cent reconciliation tolerance. Primary/foreign keys and indexing added after profiling. Preserve raw values and quarantine/flag anomalies; avoid treating unknown or missing data as zero except explicitly justified. City/state are sufficient for dashboard maps. File export fallback from same ETL rules.

Phase 2 implemented and validated eight tables. See PHASE_02_ETL.md for actual fields and reports/phase2/SUMMARY.md for evidence. No raw geolocation fact join.
