# Phase 3 — PostgreSQL analytics and independent Python validation

## Reproduce
Run Phase 2 ETL and validation first (docs/PHASE_02_ETL.md).
For local Windows, load the warehouse once using load_postgres.py, then:
```powershell
.venv\Scripts\python.exe scripts\run_analytics.py
.venv\Scripts\python.exe scripts\validate_analytics.py
.venv\Scripts\python.exe scripts\plot_analytics.py
```
On Linux in a restricted environment, install optional pgserver==0.1.4 and use `python scripts/run_analytics.py --standalone`. This initializes a temporary genuine PostgreSQL 16.2 cluster (no network socket), loads curated CSVs, builds views and exports ordered results. It removes the temporary cluster after use. Standard network loader remains unverified here; the same SQL is used.
Outputs are generated under reports/generated/analytics. Full per-customer RFM and per-product ID outputs are local-only, never bundled publicly. Saved aggregate evidence is copied to reports/phase3.

## SQL views and grain
| View | Grain | Techniques |
|---|---|---|
| v_order_base | order | conformed dimension joins |
| v_analysis_window | one configuration row | fixed screened historical months |
| v_customer_first_purchase | stable customer | grouping / minimum first observed purchase |
| v_executive | whole observed dataset | conditional aggregation, safe denominator |
| v_monthly_sales | purchase month | calendar spine, CTEs, LAG, 3-row window |
| v_annual_sales | year | grouped months, LAG, full-year growth only |
| v_customer_rfm | stable customer at snapshot | CTEs, percent_rank, case classification |
| v_rfm_segments | segment | counts, sums, mean recency |
| v_cohort_retention | cohort month × age 0..23 | distinct visits, generated offsets, left joins |
| v_category_performance | category | rank, running share, item aggregation |
| v_product_performance | product | group and distinct order count |
| v_region_performance | customer state | order grain, distinct customer, delivery |
| v_delivery_satisfaction | delivery group | conditional aggregate |
| v_review_delay_correlation | all valid reviewed deliveries | Pearson correlation between signed days late and rating |
| v_payment_mix | payment type | payment fact, tender share |
| v_order_status | status | whole order population, share |

Read-only usage examples in sql/analytics/example_queries.sql. PostgreSQL views use integer minor units for money, numerical division only for ratios / means. AOV in cents; divide by 100 for BRL. Category order counts overlap for multi-category orders; payment method order counts overlap for mixed tender. Do not sum distinct counts across months/states/categories.

## Observational coverage policy
The purchase range is September 2016–October 2018 but source rows are very sparse in 2016 and the September/October 2018 tail. For comparable monthly trends, conservatively screen to January 2017–August 2018 (20 calendar months); this is a documented analyst choice, not proof of complete coverage. Keep all months and volumes in full historical totals. Screened flags are defined in v_analysis_window, which refines the Phase 2 internal-calendar-month flag. Growth requires both current and corresponding prior month screened; 3-month moving average requires three screened months. Annual growth requires 12 screened months in consecutive years, so no annual YoY claim is supported. Raw 2018 lifetime partial-year sales may still be reported with a partial-year label.

## RFM and cohort
RFM snapshot 2018-09-01 (day after final comparable month). Recency = calendar days since most recent observed delivered order. Frequency = delivered orders; monetary = delivered merchandise cents (not payment or profit). Include historical orders before snapshot, even pre-window. Score ranks via percent_rank: low recency and high frequency/monetary are favorable. Scores 1–5, ties receive same score; constant metric scores 3. Distribution is not five equal groups because frequency ties are common. Segment precedence: Champions (R/F/M >=4), Loyal (F>=4 and R>=3), At risk repeat (F>=4 and R<=2), Recent one-time (R>=4 and frequency=1), Dormant one-time (R<=2 and frequency=1), Developing (other). Heuristic labels do not predict future churn.
Cohort = first observed delivered purchase month. Count individual customers once per month. Month zero 100% by definition. Cohorts from sparse early months flagged noncomparable; activity beyond Aug 2018 is unobserved and null, not zero. For business summaries require complete_cohort, comparable_activity_month and observed. Weighted pooled retention uses total repeat customers / total cohort sizes for cohorts old enough to reach offset.
Repeat rate is customers with >=2 delivered orders anywhere within selected time scope / all purchasing customers, distinct stable customer IDs (not customer_id). Monthly repeat rate measures within-month repetitions, not cohort retention. New customer means first observed delivered purchase; left-censoring means actual first-ever purchase unknown.

## Validation
Python independently reads serialized facts and dimensions, rebuilds metric logic using pandas groupby, date operations, rank and correlation, then compares every exported row and column. Exact count/cents/key/label comparisons; ratios/means use absolute 1e-7 and relative 1e-10 tolerance. Missing values match only missing values. SQL and Python source same validated warehouse; Phase 2 separately checked raw against curated data. Test evidence is recorded in reports/phase3. Charts regenerated only after PASS.
