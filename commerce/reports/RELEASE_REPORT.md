# RetailIQ Commerce — local release verification (23 December 2026)

## Scope
Existing historical Olist artifacts preserved. New operational records are synthetic INR demo data. No real payment or delivery. The user-supplied historical URL is https://retailiq-web-five.vercel.app; live re-verification was blocked (browser connection timed out, search fetch not accessible). Vercel Hobby team discovered, retailiq project search returned no project, so no replacement or domain change was attempted.

## Recorded test evidence
| Check | Outcome |
| --- | --- |
| Python API integration on PostgreSQL 16.2 | 6/6 groups pass, including 2 concurrent buyers for last unit: one HTTP 201 and one HTTP 409 |
| SQLite test fallback | 5 passed, 1 skipped (not concurrency evidence) |
| PostgreSQL single-user DDL/lifecycle | 11 tables, DDL, row-lock syntax, checkout transaction, rollback, committed data fresh process PASS |
| Next.js optimized production export | PASS, TypeScript and static pages |
| Chromium real network | 13 journey checks, actual Next/FastAPI/PG loopback HTTP, 0 page errors, 7 captures |
| Backend restart | 12 catalog products, 1 confirmed order persisted, 899900 paise booked (synthetic order), first full harness. Latest rerun restart readiness connection refused; browser journey itself passed. Readiness retry added. |
| Historical unit test | 17/17 pass |
| Historical PBIP/PBIR offline static checks | 153 documents, 150 field bindings, 36 targets, bounds PASS; prior online 153/153 evidence preserved |
| Historical Olist ETL/SQL | Prior independently verified 1,007,605 cells zero mismatches, unchanged source; no new full dataset ETL rerun this commerce checkpoint |
| Hosted backend, managed DB, TLS, production CORS | BLOCKED, not verified |
| Vercel commerce | BLOCKED pending isolated database/API URL and project authorization |
| Portfolio update | Deferred until successful deployed end-to-end verification |
| Native Desktop | Pending Windows acceptance as before |

The actual test scripts and logs are retained. The earlier intercepted browser attempt failed due to waiting for a product off the first page; final test uses real HTTP and selects visible products. The 7 screenshots are actual local Chromium captures, not public production or native Desktop screenshots. No real PII. Operational screenshots include one fictional demo order.
API: 36 method/path operations across 29 paths, 11 transactional tables. Catalog 12 synthetic products, 4 categories, 4 generated image assets. No cloud resources created or paid services started. Render workspace had existing apps but no PostgreSQL instance; no changes made. Use a new free isolated DB and deploy via commerce/README.md.
