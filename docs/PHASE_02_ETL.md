# Phase 2 — reproducible ETL and dimensional warehouse

## Commands (Windows PowerShell)
From the extracted RetailIQ directory, obtain the source CSVs from the official Kaggle page (see DATASET.md).
```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe scripts\check_sources.py
.venv\Scripts\python.exe scripts\run_etl.py
.venv\Scripts\python.exe scripts\validate_exports.py
```
All outputs are regenerated under data/processed and reports/generated. The ZIP contains code and aggregate evidence, not row-level data. Do not commit raw/processed data. The ETL fails on unexpected structural key, reference, timestamp or money format errors rather than silently dropping rows. It writes curated CSV only after all in-memory checks pass. Run the independent export validator before loading.

## PostgreSQL local setup
Install supported PostgreSQL x64 and pgAdmin from https://www.postgresql.org/download/windows/ (target version 17; DDL independently verified with PostgreSQL 16.2). Open pgAdmin and connect to local server. In the Query Tool for the default postgres database, run with a private strong password:
```sql
CREATE ROLE retailiq LOGIN PASSWORD 'REPLACE_LOCALLY_WITH_PASSWORD';
CREATE DATABASE retailiq OWNER retailiq;
```
Run CREATE DATABASE separately, outside a transaction. If already created, do not repeat. Role owns only intended project database; no superuser required.
Copy .env.example to .env and set the five PG variables (port if different). Never commit or send password. DATABASE_URL may alternatively be supplied as an environment variable; avoid embedding it in scripts.
```powershell
Copy-Item .env.example .env
notepad .env
.venv\Scripts\python.exe scripts\load_postgres.py
```
Loader uses psycopg COPY FROM STDIN, creates the dedicated retailiq schema inside the configured database, verifies counts and sums, then commits in one transaction. If reloading before later phases, use explicit --replace; it drops only the eight known tables in reverse dependency order, does not CASCADE, and will refuse to destroy later dependent views. Avoid --replace if you have customized the schema. This networked loader is not yet end-to-end tested because the workspace denies server sockets; actual DDL, COPY, constraints, commit and validation were tested under standalone PostgreSQL 16.2.

## No database? Use CSV fallback
The same eight validated CSVs are the source for Power BI Desktop. In Phase 4, import from data/processed with correct data types (particularly postal prefixes text, integer cents, date keys integer and calendar dates date). Derive BRL by dividing cents by 100; do not sum tender value and merchandise sales together. Retain a separate source-of-truth for SQL validation.

## Standalone verification (Linux only)
The executor installed pgserver==0.1.4 as an optional test dependency, not a Windows requirement.
```bash
python -m pip install pgserver==0.1.4
python scripts/verify_postgres_standalone.py
```
Runs actual PostgreSQL 16.2 with an ephemeral private cluster, standalone backend, server-side COPY, constraints, exact row/sum checks and a fresh-process post-commit check. No network service required; cluster removed after test. On systems permitting sockets, scripts/test_embedded_postgres.py is an optional client-loader integration test (not passed here, socket denied).

## Output dictionary and modeling notes
| Table | Key | Principal fields |
|---|---|---|
| dim_date | date_key integer YYYYMMDD | calendar_date, year, quarter, month, month_start, year_month, complete purchase month flag |
| dim_customer | customer_id text | customer_unique_id repeat-purchase identity, customer_zip_code_prefix text, city, state |
| dim_product | product_id text | original category, translated/fallback category_name, physical attributes, product name/description lengths and photo count |
| dim_seller | seller_id text | seller_zip_code_prefix text, city, state |
| fact_order | order_id text | customer_id, lifecycle timestamps, three date keys, status and delivered flag, item/payment counts, cents totals, representative review row id/score, days and on-time |
| fact_item | order_id + order_item_id | product, seller, shipping limit, price_cents, freight_value_cents, order customer/date/status |
| fact_payment | order_id + payment_sequential | payment_type, installments, payment_value_cents, order customer/date/status |
| fact_review | review_row_id (1-based source record number) | nonunique original review_id, order_id, score, creation/answer timestamps, order customer/date/status |

All money in integer minor units (BRL cents); PostgreSQL bigint exact representation. Unknown product category label 'Unknown'; untranslated category uses Portuguese. Blank monetary fields mean absent source detail, not a zero amount. Lifecycle missing fields are retained. Delivery days uses exact elapsed days, nonnegative delivered orders; on_time compares calendar dates for valid delivered orders with estimated date. Calendar spans all recorded source date roles (2016–2020), while purchases only observed September 2016–October 2018; flag Oct 2016–Sep 2018 as internal purchase months, not guaranteed complete source coverage. Use the purchase date for sales/cohort reporting; do not infer purchases after source ends.

Unique keys plus foreign keys and check constraints enforced; child fact composite FK verifies the order/customer/date/status/flag combination. Representative review FK deferred until child loaded. Indexes support date, customer, category, seller, tender and order joins.
Power BI model should use single-direction conformed dimensions to facts, not fact-to-fact relationships. Customer unique ID is different from source customer_id. Keep item/product sales scope separate from payment and order metrics.
