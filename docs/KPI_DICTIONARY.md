# KPI dictionary (proposed analytical definitions)
Default date axis: source order purchase timestamp calendar date, with timezone unspecified by source. Currency: BRL. Delivered population = order_status 'delivered'; invalid/missing fields excluded only for affected metrics and counted in quality report. Zero-denominator rates are blank, not zero. Phase 3 implementations and results are in docs/PHASE_03_ANALYTICS.md and reports/phase3.

| KPI | Definition | Grain / population |
|---|---|---|
| Merchandise sales | SUM(item.price) | item; delivered orders only |
| Freight charged | SUM(item.freight_value) | item; delivered orders; not logistics cost |
| Customer payments | SUM(payment_value) | payments for delivered orders; not net revenue |
| Delivered orders | distinct order_id | order; delivered |
| Placed orders | distinct order_id | order; all statuses, valid purchase date |
| AOV | merchandise sales / delivered orders with valid item totals | order; preaggregated item totals; flag and exclude orders without valid totals consistently |
| Purchasing customers | distinct customer_unique_id | delivered orders with known identity |
| New customers | customer first observed delivered purchase falls in selected period | full available history |
| Repeat purchase rate | customers with >=2 delivered orders within period / purchasing customers in same period | customer; explicitly filter-window based |
| Revenue MoM/YoY | (current merchandise sales - prior comparable period) / prior | monthly or yearly; suppress incomplete/unobservable periods |
| 3-month moving average | average of three completed calendar months of delivered merchandise sales | month; include observed zero-sales months, exclude partial months |
| Cancellation rate | canceled placed orders / all placed orders | order; status canceled only; unavailable shown separately |
| On-time delivery rate | actual delivery date <= estimated date / eligible delivered orders | order; compare calendar days, nonmissing and valid dates |
| Average delivery days | average elapsed purchase-to-delivery time in days | eligible delivered orders with nonnegative durations |
| Review score | mean of one representative valid 1–5 score per reviewed order | order; latest by answer timestamp, deterministic tie-break after profiling; unrated excluded |
| Payment method share | sum of tender value for method / all tender value | delivered payment rows; no product-level allocation |
| RFM | recency days as of day after last complete observed month; frequency distinct delivered orders; monetary merchandise sales | customer_unique_id; only observed eligible orders before snapshot |
| Cohort retention | distinct cohort customers purchasing in month offset / cohort size at offset 0 | customer x month; cohort = first observed delivered purchase month; right-censored/unobserved cells blank |
| Category Pareto | cumulative merchandise sales / total selected category sales | delivered item; deterministic sales descending, category tie break |
| Regional sales | merchandise sales by customer state at order | delivered item |

RFM scoring: quintile-based where data supports it, tie-aware with documented deterministic rules and an explicit sparse/degenerate fallback; no arbitrary labels presented as causal. Freeze an as-of date from observed data, not current date. Acquisition and retention are left-censored by dataset start. Coverage screening in Phase 3 restricts comparable trends to Jan 2017–Aug 2018, with sparse early and tail months excluded. This is a conservative analytical window, not proof of complete source coverage.
