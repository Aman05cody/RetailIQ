from pathlib import Path
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
import sys,json
ROOT=Path(__file__).resolve().parents[1];out=Path(sys.argv[1]);s=getSampleStyleSheet()
s['Title'].textColor=colors.HexColor('#152337');s['Heading1'].textColor=colors.HexColor('#168491')
story=[]
def p(t,style='BodyText'):story.append(Paragraph(t,s[style]));story.append(Spacer(1,7))
def table(rows):
 tbl=Table([[Paragraph(str(c),s['BodyText']) for c in row] for row in rows],colWidths=[235,270],repeatRows=1)
 tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#d5eceb')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f5f9')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7)]));story.append(tbl);story.append(Spacer(1,10))
p('RetailIQ | Verified metrics report','Title');p('Final release audit • 23 December 2026 • Historical Olist dataset','Heading2')
p('Scope: independent non-commercial educational analytics; BRL merchandise amounts are not accounting revenue. Values calculated from actual source CSVs. Native Desktop execution is not verified.')
table([['Business metric','Verified value'],['Placed / delivered orders','99,441 / 96,478'],['Delivered merchandise','R$13,221,498.11'],['AOV (merchandise)','R$137.04'],['Purchasing / repeat customers','93,358 / 2,801'],['Repeat rate','3.00%'],['On-time among eligible orders','89,936 / 96,470 (93.23%)'],['Mean review, on-time vs late','4.29 vs 2.27 (association only)'],['Top five product categories','39.83% merchandise contribution'],['Pareto threshold','18 categories to reach 80%']])
p('Verification evidence','Heading1')
table([['Check','Actual result'],['Fresh ETL','28 checks; eight files identical; zero per-order discrepancies'],['PostgreSQL and pandas','13 exports; 1,007,605 cells, zero mismatches'],['Unit tests','17/17 passed'],['Browser dataset','8 tables / 693 rows match fresh SQL'],['Displayed KPIs','24/24 exact expected values'],['Interaction checks','Six pages; theme, metric, period, cohort and tooltip passed; mobile no horizontal overflow; 0 console/page errors'],['Native report schema','153/153; 150 field bindings; 36 nav targets; no overlap'],['Repository scan','Pattern scan passed; raw/row-level files excluded']])
story.append(PageBreak());p('Executive browser snapshot','Heading1')
img=Image(str(ROOT/'preview/screenshots/Executive_Dark.png'),width=490,height=490*981/1440);story.append(img)
p('Actual local Chromium render, not native Power BI or production screenshot.')
p('Release and limitations','Heading1');p('Vercel Hobby account confirmed; static source upload accepted, production creation HTTP 403 forbidden. No production URL, no portfolio modification. Native PBIP refresh, DAX acceptance (157 prepared cases), actual visuals and PBIX Save As still require Windows. Network PostgreSQL client has not been end-to-end verified; standalone PostgreSQL was executed. No subscriptions or paid resources created.')
p('Source: Olist and collaborators, Brazilian E-Commerce Public Dataset, https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Adaptations under CC BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/. Raw and row-level exports excluded.')
p('Evidence: reports/release/; full reproducible source and Windows steps in project archives.')
SimpleDocTemplate(str(out),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=40,bottomMargin=40,title='RetailIQ Verified Metrics Report').build(story)
