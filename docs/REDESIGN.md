# RetailIQ | Midnight & Tide redesign

## Browser preview
Open `preview/RetailIQ_Preview.html` in Chrome, Edge or another modern browser. No server or API key needed. All six dashboard tabs use the same independently reconciled aggregate data as the earlier release. The visual style now has a dark navigation rail, responsive analytical canvas, highlighted first KPI, data-focused charts, chart tooltips and cleaner tables. Switch theme using the top-right sun/moon control. Executive chart controls switch sales, delivered orders or new observed customers, and comparable months vs all months; only that chart changes, not full-historical KPI totals. Cohort offset remains interactive. Product page includes an actual cumulative Pareto contribution with 80% threshold. Payment-method donut represents delivered tender share; not merchandise. All design screenshots in preview/screenshots are actual browser captures, not native Power BI screenshots.

## Native Power BI
The PBIR source report now has left rail navigation and a dark midnight canvas with light chart containers, clean title hierarchy and revised palette. The 114 original analytical/navigation visual definitions are retained plus 28 new navigation-context textboxes (142 total). All original data bindings, measures, filters and navigation actions preserved. `powerbi/report_layout.json` and `reports/redesign/VISUAL_MAPPING.md` specify exact revised roles and positions. Apply `powerbi/theme/RetailIQ.theme.json` once in Desktop. Native Power BI rendering and interaction validation remain pending; the HTML design and dark/light switch are independent, not claimed to run inside native Desktop.

## Reproduction
- `python scripts/build_preview.py` from repository root.
- Optional Playwright: `python scripts/capture_preview.py` with compatible Chromium installed; set CHROMIUM_PATH if necessary.
- `python scripts/build_report_pages.py` refreshes seven authored PBIR pages. Run `python scripts/validate_report_pages.py --online-schema` and `python -m unittest discover -s tests -v`.
- Do not regenerate the Phase 4 starter model alone over the authored report; see FINAL_HANDOVER.md.
- Review screenshots and execute the Windows acceptance checklist before publishing. No GitHub push, portfolio change, or paid service creation occurred during this redesign.
