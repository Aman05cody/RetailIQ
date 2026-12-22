# RetailIQ | End-to-end study companion
Aman Prasad Bari · Independent non-commercial portfolio project

## 1. Problem framing
RetailIQ answers four operational questions: sales evolution, customer repeat purchasing, product/category contribution, and delivery satisfaction. Olist supplies nine anonymized tables (historical 2016–2018 Brazilian marketplace). The project defines merchandise as delivered item price in BRL, not net revenue or profit. AOV divides merchandise by delivered orders. Repeat rate divides customers with at least two delivered orders by purchasing customers. On-time uses only delivered orders with both relevant date values. Measure denominators before interpreting percentages.

## 2. Architecture and implementation
Source CSVs -> Python/pandas validation and ETL -> PostgreSQL dimensional model -> SQL views and Python reconciliation -> CSV imports -> Power Query M -> Power BI relationships and DAX -> six dashboards. The browser preview uses verified aggregate outputs, separately from Power BI. No ML model is trained; customer segments and cohort calculations are analytical rules.

The warehouse stores order, item, payment and review facts at different grains. Customer, product, seller and calendar dimensions supply descriptive attributes. Joining all fact tables directly produces fan-out: a two-item three-payment order becomes six rows. Instead aggregate each fact by order before joining. Order customer_id is order-specific; customer_unique_id ties repeat purchases together. Postal prefixes remain strings, geolocation is not joined because keys repeat. Review events remain at row grain, with one representative score selected per order. Dates become stable integer keys and timestamps; alternate delivery and estimated date roles are inactive in the semantic model to avoid ambiguity.

## 3. Python pipeline walkthrough
- check_sources.py checks necessary filenames, required headers and SHA-256; source_manifest records origin. It is not a row-quality test.
- run_etl.py: read_sources keeps postal IDs as strings; profile reports types, missing counts, duplicates and keys. cents converts validated nonnegative monetary amounts to integer cents. date_key makes YYYYMMDD. build parses timestamps, verifies candidate keys except known nonunique geolocation/reviews, checks foreign keys, builds dimensions and facts, aggregates money per order and reconciles exact totals. main writes independent files and audit JSON.
- validate_exports.py re-reads raw and serialized exports independently, using integer-cent conversion and counters; catches serialization or transformation defects.
- load_postgres.py creates schema and copies data transactionally; PostgreSQL primary and foreign keys enforce integrity. Explicit replacement avoids accidental overwrites.
- run_analytics.py runs the same SQL views in a server or optional Linux single-user PostgreSQL, exports ordered results; validate_analytics.py reconstructs the view calculations using pandas and compares every field. Counts, money and keys use exact comparisons; fractional metrics use declared numeric tolerances.
- prepare_powerbi.py checks inputs and creates typed import CSVs (including RFM/cohort extracts). configure_powerbi_path.py changes the local absolute path, not relationships. generate_powerbi.py serializes the semantic model; build_report_pages.py creates report visuals, pages and interactions. check_powerbi.py checks model references and source data; validate_report_pages.py validates report structure/layout. Neither executes the DAX engine.
- build_preview.py embeds only aggregate CSVs as JSON in a standalone HTML template; capture_preview.py exercises six navigation tabs, cohort selection, mobile width and JS errors using Playwright.
- Tests use synthetic small fixtures to exercise known edge cases. Real-data validation is a separate integration check.

## 4. SQL view map and rationale
| View | Purpose and technique |
|---|---|
| v_order_base | Consistent order grain and customer/time fields; reusable foundation. |
| v_analysis_window | Jan 2017–Aug 2018 comparable window, excludes sparsely observed boundary months. |
| v_customer_first_purchase | MIN delivered month per stable customer; observed acquisition, not lifetime truth. |
| v_executive | Conditional aggregation; distinct customers, repeat and delivery denominators, currency cents. |
| v_monthly_sales | Month spine, LAG, year-lag and rolling averages; suppress incomplete comparisons. |
| v_annual_sales | Annual summary, only compare complete adjacent years. |
| v_customer_rfm | Fixed recency/frequency/monetary snapshot, tied score ranks, rule-based segments. |
| v_rfm_segments | Group fixed customers by segment; sum counts/value. |
| v_cohort_retention | First-month cohorts, offsets and observed activity; unobserved offsets NULL. |
| v_category_performance | Item-grain category aggregates, ranking, share and cumulative Pareto. |
| v_product_performance | Product-level delivered items and value; deterministic rank/ties. |
| v_region_performance | State of customer, order metrics and eligible delivery status. |
| v_delivery_satisfaction | On-time/late/unknown grouping; score and low-score share with reviewed denominator. |
| v_review_delay_correlation | Pearson association over valid paired review/date observations. |
| v_payment_mix | Tender value by method, not merchandise revenue; multiple payment methods possible. |
| v_order_status | Counts and proportion of all placed orders by status. |

Read the full SQL appendices in order: schema creates tables and constraints; views define computations; examples answer business questions using SELECT, WHERE, ORDER BY, scalar subqueries and LIMIT. CTEs break complex calculations into reusable stages. Window functions preserve rows unlike GROUP BY; LAG compares prior rows only after creating a complete month spine. NULLIF prevents division by zero. Use EXPLAIN ANALYZE locally to inspect execution, not as a claimed benchmark.

## 5. Power Query and DAX
The import parameter RetailIQDataFolder points at locally generated CSVs. Each M script reads binary CSV content using Csv.Document and selects/promotes headers and explicit types. Whole number cents prevent drift, text identifiers preserve leading zeroes. Load all ten imports (eight warehouse tables plus disconnected snapshot/cohort tables). Model one-to-many relationships and single direction filtering. Date table covers all roles. Measures evaluate at filter context; calculated columns materialize at refresh.

DAX examples: COUNTROWS counts fact rows; CALCULATE evaluates an expression under modified filter context; KEEPFILTERS intersects instead of replacing an existing filter; DIVIDE returns blank for invalid denominators; DISTINCTCOUNT counts stable customers; SUMX iterates a per-row expression. Date-shift measures return blank if incomplete windows make growth misleading. RFM snapshot must not pretend to respond to transaction-date filters. Cohort weighted retention divides total eligible active by total eligible cohort size; mixing multiple offsets is meaningless. Products use item-grain measures because product does not filter unrelated order/payment metrics. The full DAX catalog and M scripts follow in appendices. All 49 measures are authored, not executed in Desktop here.

## 6. Actual results and communication
99,441 placed and 96,478 delivered; R$13,221,498.11 delivered merchandise; R$137.04 AOV; 93,358 purchasing customers and 2,801 repeat customers (3.00%); 89,936 / 96,470 eligible delivered orders on time (93.23%). On-time vs late reviewed groups averaged 4.29 vs 2.27; association only. Jan–Aug comparable 2018 versus 2017 grew 141.13%; missing boundary coverage limits interpretation. Five leading categories account for 39.83%, 18 reach 80%; prioritize category capacity and service diagnostics. The data lacks cost, refunds, campaign exposure, modern demand or controlled interventions. Distinguish merchandising from accounting revenue. Report historic verified figures, not estimated business impact. Refer to original detailed metrics in reports/phase3/BUSINESS_INSIGHTS.md.

## 7. Interview questions and answers

## 8. Practical exercises (with verification targets)
1. Rebuild all eight CSVs from raw source; compare hashes to existing outputs and investigate differences.
2. Query category rank and cumulative share; confirm that 18 categories reach at least 80% of merchandise sales.
3. Write a SELECT with a subquery to filter state delivery rates below national rate; report denominator and order count.
4. Recalculate AOV from integer cents and delivered order count; expect R$137.04 (display rounded).
5. Make a tiny fixture with two items and three payments; prove naive joining returns six rows, then aggregate separately.
6. Compare RFM segmentation results at a different snapshot date in a scratch branch; explain why labels change.
7. Recompute M1 weighted cohort retention, expect 420 / 86,950 = 0.48%; distinguish observed zero from censored null.
8. Open the PBIP on Windows and refresh. Clear slicers, run Validate_01 through Validate_06 and compare all 157 prepared expected cases.
9. On the Product page, select one category and drill through; validate item-level metric filtering. Test back and page navigation.
10. Make a one-minute project pitch with one quantified finding and one limitation; avoid accounting revenue or causal claims.

## 9. Resume bullet options (verified)
- Built a Python and PostgreSQL dimensional analytics pipeline from nine Olist CSVs containing 1,550,922 relational rows and 99,441 orders; produced eight curated tables with 552,515 total rows and exact monetary reconciliation.
- Developed 16 reusable SQL views and independently reconciled 13 analytical exports against pandas across 1,007,605 values, recording zero mismatches.
- Analyzed 93,358 purchasing customers using rule-based RFM and 552 cohort month-offset cells with explicit censoring; authored a 49-measure Power BI semantic model and six report pages (native Desktop acceptance pending).

## Source and next steps
Source: Olist and collaborators, Brazilian E-Commerce Public Dataset, https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce (CC BY-NC-SA 4.0). This project is independent, educational, non-commercial. Do not redistribute raw or row-level records or claim native Power BI execution until verified. The complete project ZIP contains the original code, validation outputs and browser preview.
