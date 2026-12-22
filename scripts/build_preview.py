"""Self-contained offline HTML design preview from verified aggregate SQL output."""
from pathlib import Path
import json,pandas as pd
ROOT=Path(__file__).resolve().parents[1]
ref=ROOT/"reports/phase3"
MAPPING={"executive":"v_executive","monthly":"v_monthly_sales","categories":"v_category_performance","regions":"v_region_performance","rfm":"v_rfm_segments","delivery":"v_delivery_satisfaction","payment":"v_payment_mix","cohorts":"v_cohort_retention"}
data={k:json.loads(pd.read_csv(ref/(v+".csv")).to_json(orient="records",double_precision=15)) for k,v in MAPPING.items()}
html=(ROOT/"preview/template.html").read_text(encoding="utf-8").replace("__DATA__",json.dumps(data,ensure_ascii=False).replace("</","<\\/"))
(ROOT/"preview/RetailIQ_Preview.html").write_text(html,encoding="utf-8")
print("Browser preview built, bytes",len(html.encode()))
