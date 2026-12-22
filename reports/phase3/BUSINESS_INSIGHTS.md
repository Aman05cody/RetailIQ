# RetailIQ | Business analytics findings
**Historical Olist marketplace data • Phase 3 • Verified 22 December 2026**

Scope: all observed source orders from September 2016–October 2018; merchandise, freight, tender and customer figures restricted to delivered orders. Currency BRL. Not accounting sales, margins or current business performance. Monthly growth uses screened Jan 2017–Aug 2018; the sparse beginning and near-empty tail are excluded from comparisons.

## Executive snapshot
| Metric | Verified result |
|---|---:|
| Placed orders | 99,441 |
| Delivered orders | 96,478 |
| Delivery-status share | 97.02% |
| Gross merchandise value, delivered | R$13,221,498.11 |
| Freight charged, delivered | R$2,198,275.64 |
| Tender value, delivered | R$15,422,461.77 |
| Merchandise AOV | R$137.04 |
| Purchasing customers | 93,358 |
| Repeat customers (2+ delivered orders over observed history) | 2,801 |
| Repeat purchase rate | 3.00% |
| Canceled orders | 625 (0.63% of placed orders) |
| Unavailable orders | 609 (0.61% of placed orders) |
| On-time delivered orders / eligible | 89,936 / 96,470 (93.23%) |
| Mean delivery duration | 12.56 days (96,470 eligible) |
| Mean representative review | 4.16/5 (95,832 reviewed delivered orders) |

## 1. Sales trends
November 2017 was the highest observed comparable month: R$987,765.37 delivered merchandise sales, 7,289 delivered orders, 52.37% MoM growth from October 2017. January–August 2017: R$2,993,456.13; corresponding 2018 months: R$7,218,125.12 (+141.13% approximately). Compare the eight-month periods rather than full-year values, because only 2017 has all 12 screened months. Coverage could affect the apparent growth; do not infer causes or extrapolate to current performance.
Recommendation: use seasonal benchmarks, scrutinize November demand and prepare capacity for peak observed periods; verify against more complete records.

![Monthly merchandise sales](charts/monthly_sales.png)

## 2. Customer intelligence and retention
Lifetime observed repeat rate is 3.00%; a customer can repeat across months while not repeating within any individual month. RFM snapshot is 2018-09-01, covering 93,358 customers with 96,478 delivered orders. Scores are rank-based and tie-aware, labels are heuristics (not a predictive model).

| Segment | Customers |
|---|---:|
| Dormant one-time | 36,392 |
| Recent one-time | 36,118 |
| Developing | 18,047 |
| At risk repeat | 997 |
| Champions | 931 |
| Loyal | 873 |

Weighted cohort retention among comparable cohorts old enough for each offset:
| Month offset | Cohorts | Active customers | Cohort-size denominator | Retention |
|---|---:|---:|---:|---:|
| 1 | 19 | 420 | 86,950 | 0.48% |
| 3 | 17 | 192 | 75,123 | 0.26% |
| 6 | 14 | 128 | 55,261 | 0.23% |
| 12 | 8 | 36 | 21,401 | 0.17% |

Recommendations: prioritize post-delivery engagement tests with recent one-time purchasers and investigate the 997 repeat customers who are less recent. Do not assert actual churn: repeat purchase opportunities, customer identity linkage and left/right censoring constrain these metrics.

![Retention cohort heatmap](charts/cohort_retention.png)

## 3. Product and geographic performance
74 category labels and 32,216 distinct delivered-product IDs in the analytics outputs. Health & beauty leads by merchandise sales (R$1,233,131.72, 9.33%), followed by watches & gifts (R$1,166,176.98), bed/bath/table (R$1,023,434.76), sports/leisure (R$954,852.55) and computers/accessories (R$888,724.61). Top five represent 39.83%; 18 categories reach at least 80% of sales. These are contribution measures, not margins.
São Paulo (SP) leads with R$5,067,633.16 (38.33% of delivered merchandise) and 40,501 delivered orders. Rio de Janeiro (RJ) has R$1,759,651.13 in sales and 87.89% eligible on-time deliveries versus SP's 95.51%. Prioritize service diagnostics in high-volume, lower-timeliness regions, not automatic attribution to seller or carrier.
![Top categories](charts/top_categories.png)

## 4. Logistics and customer satisfaction
| Delivery group | Eligible delivered orders | Reviewed orders | Mean score | 1–2 star share among reviewed |
|---|---:|---:|---:|---:|
| On time | 89,936 | 89,443 | 4.29 | 9.27% |
| Late | 6,534 | 6,381 | 2.27 | 62.42% |
| Unknown delivery | 8 (ineligible for on-time rate) | 8 | 4.50 | 12.50% |

Late orders average 33.95 delivery days vs 11.00 days for on-time. Pearson correlation between signed days relative to estimated delivery and review rating is −0.2674 (95,824 valid paired reviewed orders). The 2.02-point review gap is an association, not a causal estimate. Review coverage and category/geography confound comparisons. Investigate exception workflows, delivery promises and support cases; test interventions with proper controls.

![Delivery reviews](charts/delivery_reviews.png)

## 5. Payment methods and cancellation
Credit card represents 78.46% of delivered tender value, boleto 17.96%, voucher 2.22%, debit card 1.35% (rounding). One order can have multiple methods. Currency is tender, not merchandise revenue; no profit inference. Canceled and unavailable statuses are separately tracked (625 and 609 orders). Investigate cancellation reasons with operational data rather than infer them from status alone.

## Verified technical evidence for later resume use
- Implemented 16 reusable PostgreSQL views, with 13 analytical CSV exports independently reconciled against Python; 1,007,605 cells checked, zero mismatches.
- Evaluated 93,358 purchasing customers using tie-aware RFM and 552 cohort month-offset cells with explicit censoring.
- Analyzed 74 category labels, 32,216 delivered-product IDs and 27 states; calculated ranking and Pareto contribution at correct item grain.
- Four reproducible statistical charts and aggregate evidence. No native Power BI report yet.

## Method and limitations
Historical sample, anonymized identities, no costs, profit, returns, campaign exposure, current demand or complete market coverage. No predictive claims. 2016 and tail months sparse; coverage screening is a conservative decision, not proof of completeness. Raw geography not joined to avoid row multiplication. Distinct customer/order counts may overlap categories and periods. Missing values excluded only from affected denominators. SQL views verified with PostgreSQL 16.2 standalone rather than a network server. Python independently compared all 13 exports at every field using exact counts/keys/cents and documented numeric tolerances. Source and license attribution in docs/DATASET.md.
