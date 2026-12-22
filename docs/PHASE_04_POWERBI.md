# RetailIQ Phase 4 — Power BI Desktop implementation
**Status:** native text project authored, data and structure validated offline; opening, refreshing and executing DAX in Power BI Desktop remain to be verified. No PBIX has been fabricated. The starter page intentionally has no visuals; dashboard construction is Phase 5.

## Fastest Windows workflow
1. Install the latest free Power BI Desktop (64-bit) from https://learn.microsoft.com/power-bi/fundamentals/desktop-get-the-desktop and Python 3.12 x64 from python.org. Close Desktop if open.
2. Extract the cumulative ZIP into a short path. The folder containing README.md and Setup_RetailIQ.cmd is the project root, e.g. C:\RetailIQ.
3. Double-click **Setup_RetailIQ.cmd** in File Explorer (or from Command Prompt). It installs pinned Python dependencies in .venv, downloads the original public Olist dataset if missing, validates each source checksum, runs ETL, generates the 10 local import CSVs, reconciles aggregate SQL references, and points the native project to the actual local data folder. No API key, PostgreSQL server or paid Microsoft plan is needed. Allow local disk space for the raw, processed and import CSVs and the Python environment (several GB recommended).
4. If Kaggle blocks direct download, open https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce, sign in, Download and extract all nine original CSVs directly into `data\raw`. Rerun Setup_RetailIQ.cmd. The source is pinned; if Kaggle changed the archive, manually confirm original file checksums in docs/source_manifest.json rather than bypassing verification.
5. Open **powerbi\RetailIQ\RetailIQ.pbip** from Power BI Desktop via File > Open > Browse (or double-click it). Keep RetailIQ.Report and RetailIQ.SemanticModel beside it. Recent Desktop releases support PBIP/PBIR; if unavailable, update or enable the project/report format setting where offered. If Desktop reports an opening error, photograph/copy the full error; follow the manual fallback below rather than rebuilding everything blindly.
6. Select Home > Refresh. On a first refresh, if prompted for credentials or privacy level, select the local folder source and an appropriate local privacy level (no credential is embedded). If the error is File not found, use Home > Transform data > Edit parameters (or Transform Data > Manage Parameters), set RetailIQDataFolder to the full path of `data\powerbi_import`, e.g. C:\RetailIQ\data\powerbi_import, Close & Apply, then Refresh.
7. In Model view, confirm the 10 tables, 12 relationships (10 active, 2 inactive); select dim_date and use Table tools > Mark as date table with calendar_date if not already marked. Verify continuous date calendar and single-direction edges; disable Auto date/time for this file if enabled (File > Options and settings > Options > Current File > Data Load).
8. In Report view, View > Themes > Browse for themes, select **powerbi\theme\RetailIQ.theme.json**. This is not automatically imported in the starter report.
9. Save the project (Ctrl+S). Do not publish or share row-level data. The model is import mode; credential-less offline data preparation is independent of SQL. The source license is CC BY-NC-SA 4.0.

## What to send back for Phase 4 Desktop verification
- Screenshot of the Model view after refresh (all tables and relationships).
- In DAX Query view (left-side DAX icon), open each of the six validation tabs if preloaded. If not, create a new query and paste the corresponding `powerbi\dax\Validate_01.dax` through `Validate_06.dax`. Click Run. Results have Check, Expected, Actual, Tolerance and Status columns. All 157 expected checks should show PASS; any FAIL or error needs troubleshooting, not concealment. Copy all results or screenshots of failures and the total checks. Here the expected values are SQL-backed; the DAX queries themselves are not yet executed on Desktop.
- Screenshot confirming refresh succeeded / any full error messages. A blank starter page is expected: there are no dashboard visuals until Phase 5.
- Save local PBIP/PBIX; optionally use File > Save As > Power BI Desktop file (.pbix) after verification if supported. Do not send passwords or publish dataset.

## Manual alternative (if native text project cannot load)
Power BI Desktop > Blank report > Home > Transform data. In Power Query create a Text parameter named RetailIQDataFolder using Manage Parameters > New Parameter, type Text, current value local import directory. For each of the ten files under powerbi/power_query excluding RetailIQDataFolder.m:
- Home > New Source > Blank Query; select Advanced Editor; replace editor contents with file; Done. Rename query exactly to the filename without .m.
- Close & Apply once all ten queries are created. Types are defined in M; integer cents and date keys must stay Whole Number, postal prefixes Text, dates Date and booleans True/False. Don't use auto-detected types for IDs.
- Model view > Manage relationships > New; configure each row in powerbi/relationships.json. Many-to-one from fact to dim, single direction filtering from dim to fact. Do not use auto-detect/bidirectional or fact-to-fact relationships. Leave two alternate date role relationships inactive.
- Select dim_date > Mark as date table > calendar_date. Sort dim_date.year_month by year_month_sort and month_label by month.
- Select each measure's Home table from powerbi/dax/MEASURES.md, Modeling > New measure; paste the entire equation. Set its format and display folder as specified. This is the slow fallback; native PBIP predefines 49 measures.
- Apply theme and run validation queries.

## Data model
| Table | Rows | Grain |
|---|---:|---|
| dim_date | 1,827 | calendar date |
| dim_customer | 99,441 | order-specific customer_id |
| dim_product | 32,951 | product ID |
| dim_seller | 3,095 | seller ID |
| fact_order | 99,441 | order ID |
| fact_item | 112,650 | order ID + item ID |
| fact_payment | 103,886 | order ID + payment sequence |
| fact_review | 99,224 | source row ordinal |
| rfm_snapshot | 93,358 | stable customer ID, fixed 2018-09-01 snapshot |
| cohort_retention | 552 | first month × offset 0..23 |
The import is local, noncommercial, no public sharing. Stable buyer ID is copied to fact_order to calculate distinct purchasing customers and repeat customers dynamically; first-purchase flag uses earliest observed delivered timestamp. RFM/cohort values regenerated from curated facts and matched aggregate SQL evidence. No DAX calculated columns required. M parameter and files, model.bim (TMSL), enhanced PBIR report and validation queries are source-controlled. Raw and imported row-level datasets and Desktop caches excluded.
 
### Relationship wiring
All fact purchase_date_key → dim_date.date_key and fact customer_id → dim_customer.customer_id, 8 active relationships. fact_item product_id → dim_product.product_id and seller_id → dim_seller.seller_id, 2 active relationships. fact_order delivered_date_key/estimated_date_key → dim_date.date_key are inactive alternate roles. No other table joins. Use "Delivered Orders by Delivery Date" to use delivery-date relationship; default date axis is purchase month. Date dimension spans 2016–2020 to cover date roles and flags comparable months Jan 2017–Aug 2018. For a month value use year_month, not month_label alone across years. Date dimension is marked in model metadata; confirm in UI.

### Filter context and drill-through plan for Phase 5
| Page | Valid filter scope | Detail/drill-through field |
|---|---|---|
| Executive | purchase year_month/date, customer state; order KPI/status filter on order visuals only | fact_order.order_id (order detail) |
| Sales | purchase date and customer state; order-grain measures | order_id |
| Customers | purchase date and customer state for dynamic repeat/acquisition; separate fixed RFM segment slicer on snapshot visuals | fact_order.customer_id or customer_unique_id; snapshot ID only on RFM details |
| Cohorts | cohort_retention.first_month and offset_month, comparable flags built into measure; no transaction date filter | first_month |
| Products | category, product, seller, purchase date, customer state; item-grain measures only | dim_product.product_id |
| Logistics | purchase date and customer state; delivery_group on order visuals | fact_order.order_id |
| Payments (subsection of sales) | payment_type for tender measures; purchase date, customer state | payment_type |
The report visual drill-through targets are planned rather than created in Phase 4. In Phase 5, create detail page, drag correct field into drill-through Filters well, enable Keep all filters only for a compatible same-grain source, add back button, test on actual data. Do not sync incompatible slicers. Use page-level date and state slicers only across compatible fact visuals. Product/category doesn't filter order-level [Merchandise Sales], [Delivered Orders] or [Tender Value]; use [Item Merchandise Sales] and [Item Distinct Orders]. A customer state slicer does not filter disconnected snapshot/cohort. For page mixing scopes, turn off interactions into fixed snapshot visuals or separate display sections. Whole-model implicit summaries discouraged; use explicit measures.

## KPI reconciliation
| Metric | SQL expected |
|---|---:|
| Placed orders | 99,441 |
| Delivered orders | 96,478 |
| Merchandise sales | R$13,221,498.11 |
| AOV | R$137.04158575 |
| Purchasing customers | 93,358 |
| Repeat customers | 2,801 |
| Repeat rate | 3.0002785% |
| On time | 89,936 / 96,470 |
| Cancellation rate | 0.6285134% |
| Reviewed orders | 95,832 |
| RFM customers | 93,358 |
| Cohort month 1 weighted comparable | 420 / 86,950 |
Detailed expected table: powerbi/dax/validation_expected.csv. Live validation tests include full historical KPIs, every 26-month sales/MoM/YoY/rolling value, annual YoY blank, RFM segments, six cohort offsets and disconnected multi-offset blank, delivery review groups and leading category/payment filters. The SQL uses zero for observed months with no sales; DAX measure returns blank when no delivered rows, validation explicitly expects blank in such cases. Missing ratios are blank; use no fabricated zero for unobserved retention. Amount measures convert cents /100 exactly at aggregation. DAX time intelligence suppresses partial calendar-month selection and screened-out months, annual growth blank because no two consecutive fully screened years. Month comparison assumes whole month date filters.

## Reproducible commands (without setup batch)
```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts\prepare_powerbi.py --download
.venv\Scripts\python.exe scripts\configure_powerbi_path.py
.venv\Scripts\python.exe scripts\check_powerbi.py
```
To regenerate native files (with Desktop closed): `python scripts/generate_powerbi.py` then configure path again. Do not regenerate over later report edits: Phase 4 generator writes the starter report/model. Offline checks: `python scripts/check_powerbi.py --online-schema` validates public JSON envelopes when network permits. It does not execute Power Query M or the DAX engine, nor validate theme in Desktop.
References: official Power BI semantic model format https://learn.microsoft.com/power-bi/developer/projects/projects-dataset ; report format https://learn.microsoft.com/power-bi/developer/embedded/projects-enhanced-report-format ; DAX Query view https://learn.microsoft.com/power-bi/transform-model/dax-query-view .
