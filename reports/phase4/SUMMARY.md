# Phase 4 validated evidence • December 22, 2026

## Import and project construction
Ten Power BI compatible CSV import tables generated from the verified Olist warehouse, 646,425 total rows (including dimensions and snapshots, not transaction count), 94.32 MiB on disk. Raw and row-level imported CSVs remain private/local and are excluded from cumulative ZIP.
- 10 unique grains and 12 source relationship checks passed.
- 11 aggregate reference views reconciled against saved PostgreSQL outputs with 6,303 cells checked, all passed. Customer-level RFM and product ID outputs had already been fully matched in Phase 3; Phase 4 regenerates RFM independently from the same curated warehouse and tests aggregate segment totals.
- First observed acquisition flags matched monthly new customer counts for all 26 source months.
- All 102 model columns passed serialized value-type and header checks. Postal prefixes retain five text digits. Currency cents are integers.
- 49 explicit DAX measures, 12 actual modeled relationships (10 active, 2 inactive), 120 model field/measure reference checks passed. 17/17 synthetic unit tests passed.
- 7/7 Power BI project/PBIR document envelopes validated against Microsoft's published JSON schemas online. TMSL model structure and columns/wiring checked offline; no Analysis Services semantic engine validation was available.
- 157 SQL-backed Desktop DAX validation cases prepared across six query files. Actual DAX/M evaluation, theme import, PBIP open and refresh not yet tested.
- Pinned source checksum and no PostgreSQL local setup required for Power BI preparation. One-click Windows batch, manual implementation fallback, model/date/filter/drill-through guidance and custom theme provided. Batch itself not executed on Windows.

## Artifacts
- powerbi/RetailIQ/RetailIQ.pbip (native project entry; starter blank page)
- powerbi/RetailIQ/RetailIQ.SemanticModel/model.bim (TMSL model definition)
- powerbi/RetailIQ/RetailIQ.Report/definition/ (enhanced report format pages)
- powerbi/power_query/ (1 parameter + 10 M table scripts)
- powerbi/dax/ (49 formulas catalog, 157 expected validation checks across 6 runnable query scripts)
- powerbi/relationships.json and powerbi/theme/RetailIQ.theme.json
- Setup_RetailIQ.cmd; docs/PHASE_04_POWERBI.md; scripts/prepare_powerbi.py, generate_powerbi.py, configure_powerbi_path.py, check_powerbi.py

## Gate and limitation
**Package and offline verification PASS. Desktop acceptance pending.** Do not call the report live/working or create a fake PBIX. Phase 5 can author report pages from the native files, but Desktop opening, refresh, DAX results and visuals must be checked on the user's Windows machine before final release. No deployment, portfolio edits, public data redistribution, or GitHub push performed.
