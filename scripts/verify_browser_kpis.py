"""Independent exact displayed KPI assertions for static browser output."""
from pathlib import Path
import json,os
import pandas as pd
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
e=pd.read_csv(ROOT/'reports/generated/analytics/v_executive.csv').iloc[0]
cat=pd.read_csv(ROOT/'reports/generated/analytics/v_category_performance.csv')
n=lambda x:f'{int(x):,}'
pct=lambda x:f'{100*x:.2f}%'
short=lambda x:f'R${x/1e8:.2f}M'
expected={'Executive':[short(e.merchandise_cents),n(e.delivered_orders),f'R${e.aov_cents/100:.2f}',pct(e.on_time_rate)],
'Sales':[short(e.merchandise_cents),short(e.freight_cents),short(e.payment_cents),f'R${e.aov_cents/100:.2f}'],
'Customers':[n(e.purchasing_customers),n(e.repeat_customers),pct(e.repeat_rate),n(e.purchasing_customers)],
'Cohorts':['Month 1','86,950','420','0.48%'],
'Products':[n(cat['items'].sum()),short(e.merchandise_cents),n(len(cat)),pct(cat.iloc[:5].sales_share.sum())],
'Logistics':[pct(e.on_time_rate),n(e.on_time_eligible_orders-e.on_time_orders),f'{e.avg_delivery_days:.2f} d',f'{e.avg_review_score:.2f} / 5']}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':900});errors=[]; page.on('pageerror',lambda x:errors.append(str(x)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
 page.goto((ROOT/'web/index.html').as_uri())
 checks={}
 for tab,want in expected.items():
  page.locator('nav').get_by_role('button',name=tab,exact=True).click()
  actual=page.locator('.kpi-value').all_inner_texts()
  assert actual==want,(tab,actual,want)
  checks[tab]={'expected':want,'displayed':actual,'status':'PASS'}
 links=page.locator('a[href]').evaluate_all('(a)=>a.map(x=>x.getAttribute("href"))')
 assert any('kaggle.com/datasets/olistbr/brazilian-ecommerce' in s for s in links);assert any('creativecommons.org/licenses/by-nc-sa/4.0/' in s for s in links)
 assert not errors,errors
 b.close()
print(json.dumps({'status':'PASS','kpis_checked':24,'pages':checks,'console_errors':errors,'links':links,'external_link_note':'Publisher and Creative Commons pages independently located; no production deployment URL.'},indent=2))
