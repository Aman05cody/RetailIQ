"""Compile a self-contained printable study guide. Optional reportlab dependency."""
from pathlib import Path
import re,sys,textwrap
from html import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Preformatted,Image,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'learning/RetailIQ_Learning_Guide.pdf'
styles={}
for name,size,leading,col in [('title',30,36,'#122742'),('h1',19,25,'#122742'),('h2',12,16,'#087f82'),('body',10,15,'#25364b'),('small',8.5,12,'#41536a'),('code',7.5,10,'#172e43')]:
 styles[name]=ParagraphStyle(name,fontName='Courier' if name=='code' else ('Helvetica-Bold' if name in ('title','h1','h2') else 'Helvetica'),fontSize=size,leading=leading,textColor=colors.HexColor(col),spaceAfter=7 if name!='code' else 0,keepWithNext=name in ('title','h1','h2'))
story=[]
def p(t,style='body'):
 t=t.replace('–','-').replace('—','-').replace('‑','-').replace('≥','>=').replace('→','->')
 story.append(Paragraph(escape(t),styles[style]))
def code(t):
 lines=[]
 for line in t.expandtabs(4).splitlines():
  lines.extend(textwrap.wrap(line,width=104,replace_whitespace=False,drop_whitespace=False,subsequent_indent='    ',break_long_words=True,break_on_hyphens=False) or [''])
 # chunks split gracefully across pages.
 for i in range(0,len(lines),22):
  story.append(Preformatted('\n'.join(lines[i:i+22]),styles['code']))
 story.append(Spacer(1,8))
def heading(t): p(t,'h1')
def section(t): story.append(PageBreak()); heading(t)
def md(t):
 in_code=False; block=[]
 for line in t.splitlines():
  if line.startswith('```'):
   if in_code: code('\n'.join(block));block=[]
   in_code=not in_code
  elif in_code:block.append(line)
  elif line.startswith('# '):p(line[2:],'title')
  elif line.startswith('## '):heading(line[3:])
  elif line.startswith('### '):p(line[4:],'h2')
  elif line.startswith('|---'):continue
  elif line.startswith('|'):p('  •  '.join(x.strip() for x in line.strip('|').split('|')),'small')
  elif line.strip():p(line.strip().replace('**','').replace('`',''))
 if block:code('\n'.join(block))
doc=SimpleDocTemplate(str(output),pagesize=A4,leftMargin=41,rightMargin=41,topMargin=48,bottomMargin=42,title='RetailIQ | Complete project learning guide',author='Aman Prasad Bari')
heading('RETAILIQ / COMPLETE PROJECT MASTERCLASS')
p('E-commerce business intelligence & customer analytics','title')
p('Aman Prasad Bari  •  Project study companion  •  December 2026','small')
p('From public marketplace CSVs to a dimensional warehouse, SQL analytics, DAX measures and a six-page report. This handbook explains the actual implementation and includes original code appendices, interview preparation and exercises.')
p('99,441 placed orders | 93,358 purchasing customers | 16 SQL views | 49 DAX measures','h2')
p('Native Power BI report authored; Windows Desktop runtime acceptance not yet performed. The browser preview is separate from native Power BI.')
p('Contents','h1')
for x in ['1–6  Problem framing, architecture, Python, SQL, Power Query/DAX and verified findings','7  110 technical interview questions with answers','8–9  Practical exercises and verified resume bullets','Appendix A  Complete SQL schema, views, analyst queries and line-level walkthrough','Appendix B  Python ETL and source intake code','Appendix C  All Power Query import scripts','Appendix D  Complete 49-measure DAX catalog + acceptance queries']:
 p(x)
story.append(PageBreak())
heading('Architecture and warehouse map')
from reportlab.graphics.shapes import Drawing,Rect,String,Line
def diagram(nodes,edges,width=510,height=210):
 d=Drawing(width,height)
 for a,b in edges:
  x,y,w,h,lab=nodes[a];xn,yn,wn,hn,ln=nodes[b]
  d.add(Line(x+w/2,y+h/2,xn+wn/2,yn+hn/2,strokeColor=colors.HexColor('#87a5b1'),strokeWidth=2))
 for x,y,w,h,label in nodes:
  d.add(Rect(x,y,w,h,rx=7,ry=7,fillColor=colors.HexColor('#eef5f5'),strokeColor=colors.HexColor('#168491')))
  for i,line in enumerate(label.split('|')):d.add(String(x+w/2,y+h/2+8-13*i,line,fontName='Helvetica-Bold',fontSize=9,textAnchor='middle',fillColor=colors.HexColor('#152337')))
 story.append(d)
diagram([(5,145,110,47,'OLIST|9 raw CSVs'),(200,145,110,47,'PYTHON ETL|8 output tables'),(390,145,110,47,'POSTGRESQL|16 SQL views'),(390,20,110,55,'PANDAS|Reconciliation'),(200,20,110,55,'POWER BI|M + DAX'),(5,20,110,55,'BROWSER HTML|Verified aggregates')],[(0,1),(1,2),(2,3),(1,4),(3,5)],height=212)
p('Source -> ETL -> PostgreSQL and independent pandas tests. Separate Power BI imports are refreshed on Windows; browser uses verified aggregate CSVs.')
diagram([(185,130,140,50,'FACT ORDER|order grain'),(5,130,125,50,'DIM CUSTOMER|stable vs order ID'),(365,130,135,50,'DIM DATE|purchase roles'),(5,25,125,50,'FACT ITEM|order + item'),(185,25,140,50,'FACT PAYMENT|order + tender'),(365,25,135,50,'FACT REVIEW|review row')],[(1,0),(2,0),(0,3),(0,4),(0,5)],height=210)
p('Conceptual fact constellation. Product and seller dimensions join item fact; RFM/cohort snapshots disconnected. Exact model relationships in source.')
story.append(PageBreak())
study=(ROOT/'learning/STUDY_GUIDE.md').read_text()
start,end=study.split('## 7. Interview questions and answers',1)
md(start)
section('Extended technical masterclass')
md((ROOT/'learning/MASTERCLASS_EXTENSION.md').read_text())
section('7. Technical interview preparation')
qa=[line.split('|',1) for line in (ROOT/'learning/INTERVIEW_QA.tsv').read_text().splitlines() if line.strip()]
assert len(qa)>=100
for i,(q,a) in enumerate(qa,1):p(f'{i:02d}. {q}','h2');p(a)
section('8. Practice and career preparation')
md(end)
section('Actual dashboard previews')
for name in ['Executive_Dark','Sales','Customers','Cohorts','Products','Logistics']:
 p(name.replace('_',' ')+' | local Chromium render','h2')
 path=ROOT/'preview/screenshots'/(name+'.png')
 from PIL import Image as PILImage
 with PILImage.open(path) as im: w,h=im.size
 img=Image(str(path),width=500,height=500*h/w)
 story.append(img);p('Independent browser dashboard based on reconciled Olist aggregates; not Power BI Desktop or production rendering.','small')
 if name!='Logistics':story.append(PageBreak())
section('Appendix A / SQL source')
for f in ('sql/schema/warehouse.sql','sql/analytics/views.sql','sql/analytics/example_queries.sql'):
 p(f,'h2'); code((ROOT/f).read_text())
section('SQL reading companion: line-level walkthrough')
def explain_sql(line):
 t=line.strip();u=t.upper()
 for pattern,label in [
 ('CREATE OR REPLACE VIEW','Define or replace a reusable named analytical view; consumers query it without copying the logic.'),
 ('WITH ','Start named CTE stages, scoped to this statement.'),('SELECT ','Project these columns or computed expressions; preserve source grain unless grouped.'),
 ('FROM ','Choose the input relation for this stage.'),('LEFT JOIN','Preserve left-side rows while matching the right relation.'),('JOIN ','Match compatible keys from another relation; check cardinality.'),
 ('ON ','State the join key predicate.'),('WHERE ','Apply row-level eligibility before aggregation.'),('GROUP BY','Collapse rows into the listed analytical groups.'),
 ('ORDER BY','Order the result deterministically; for windows it determines sequence.'),('HAVING','Apply eligibility at the grouped result level.'),
 ('UNION','Combine compatible query result sets; ALL preserves duplicates.'),('LIMIT ','Limit returned output to the selected leading rows.'),
 ('CASE ','Conditionally choose the result from explicit business rules.'),('WHEN ','Evaluate a branch; use the corresponding result when true.'),('ELSE ','Fallback branch for remaining rows.'),
 ('--','Comment documents intent, not executable SQL.')]:
  if u.startswith(pattern):return label
 if 'NULLIF(' in u:return 'Guard denominator zero with null; undefined ratios remain blank.'
 if 'LAG(' in u:return 'Fetch a preceding period value from the ordered window; compare on a complete calendar spine.'
 if 'OVER (' in u:return 'Window calculation preserves row grain; partition/order/frame define comparison.'
 if 'COUNT(DISTINCT' in u:return 'Count distinct entities at this scope, avoiding repeated line items.'
 if 'COUNT(' in u:return 'Count eligible rows; FILTER restricts this aggregate rather than the whole query.'
 if 'SUM(' in u:return 'Add measure values at this grouping/window; cents remain integer until display.'
 if 'AVG(' in u:return 'Compute arithmetic mean of eligible non-null observations.'
 if 'CASE ' in u:return 'Conditional calculation distinguishes status/coverage and guards denominator.'
 if 'FILTER (' in u:return 'Condition narrows only the associated aggregate.'
 if 'DATE_TRUNC' in u:return 'Normalize timestamp to period boundary for grouping/comparison.'
 if 'COALESCE' in u:return 'Use fallback where specified; preserve missingness if business meaning requires.'
 if 'EXTRACT(' in u:return 'Extract calendar components to form period keys or elapsed offsets.'
 if 'RANK(' in u or 'NTILE(' in u:return 'Rank within defined ordering; ties and direction determine segmentation.'
 if '::' in t:return 'Explicit PostgreSQL type conversion preserves intended arithmetic or date semantics.'
 if t in (')','),',';',''):return 'Close the current scope or statement.' 
 return 'Continue the expression/CTE projection; read together with the preceding SELECT, join or aggregate.'
for fname in ('sql/analytics/views.sql','sql/analytics/example_queries.sql'):
 p(fname,'h2')
 for num,line in enumerate((ROOT/fname).read_text().splitlines(),1):
  if line.strip():
   code(f'{num:03d} | {line.strip()}')
   p(explain_sql(line),'small')
section('Appendix B / Python source')
for f in ('src/retailiq/source_contract.py','scripts/check_sources.py','scripts/run_etl.py','scripts/validate_exports.py','scripts/load_postgres.py','scripts/build_preview.py'):
 p(f,'h2');code((ROOT/f).read_text())
section('Appendix C / Power Query source')
for f in sorted((ROOT/'powerbi/power_query').glob('*.m')):
 p(f.name,'h2');code(f.read_text())
section('Appendix D / DAX catalog')
catalog=(ROOT/'powerbi/dax/MEASURES.md').read_text()
for block in catalog.split('### ')[1:]:
 md('### '+block)
 formula=block.split('```dax')[-1].split('```')[0]
 meanings={'COUNTROWS':'Count rows of the filtered fact table.','DISTINCTCOUNT':'Count unique business entities; do not add overlapping scopes.','CALCULATE':'Evaluate under changed filter context.','KEEPFILTERS':'Intersect additional conditions with current slicers.','DIVIDE':'Return blank for undefined ratios rather than divide by zero.','SUMX':'Iterate relevant rows and aggregate the per-row expression.','SUM(':'Aggregate additive values over current context.','AVERAGE':'Compute the mean over non-null eligible values.','VAR ':'Store an intermediate context-sensitive value for reuse.','RETURN':'Return the final computed expression.','ALLSELECTED':'Use the outer selection rather than only the current visual category.','REMOVEFILTERS':'Clear the stated filter scope; inspect denominator intent.','USERELATIONSHIP':'Activate the designated relationship for this expression.','HASONEVALUE':'Require single selection before returning a meaningful result.','IF(':'Choose output based on eligibility or context.','BLANK()':'Suppress undefined/unsupported result rather than invent zero.','RANKX':'Rank the selected categories over an expression.','DATESINPERIOD':'Build a period filter from date context.','DATEADD':'Shift a date context for period comparison.','VALUES':'Get distinct values in the current filter context.','SELECTEDVALUE':'Return one selected value, otherwise alternate/blank.'}
 used=[v for k,v in meanings.items() if k in formula.upper()]
 p('How it works: '+(' '.join(used) if used else 'Evaluates referenced measures and arithmetic in the current semantic-model filter context. Check the formula and reference outputs.'),'small')
section('DAX acceptance queries')
for f in sorted((ROOT/'powerbi/dax').glob('Validate_*.dax')):
 p(f.name,'h2');code(f.read_text())
def footer(c,d):
 w,h=A4;c.setStrokeColor(colors.HexColor('#c9d5de'));c.line(41,h-31,w-41,h-31);c.setFont('Helvetica-Bold',8);c.setFillColor(colors.HexColor('#087f82'));c.drawString(41,h-24,'RETAILIQ  /  PROJECT HANDBOOK');c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#41536a'));c.drawString(41,23,'Independent educational project | Olist, CC BY-NC-SA 4.0');c.drawRightString(w-41,23,str(d.page))
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(output, 'Q&A:',len(qa), 'bytes:',output.stat().st_size)
