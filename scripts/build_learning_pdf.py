"""Compile a self-contained printable study guide. Optional reportlab dependency."""
from pathlib import Path
import re,sys,textwrap
from html import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Preformatted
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
heading('RETAILIQ / LEARNING HANDBOOK')
p('E-commerce business intelligence & customer analytics','title')
p('Aman Prasad Bari  •  Project study companion  •  December 2026','small')
p('From public marketplace CSVs to a dimensional warehouse, SQL analytics, DAX measures and a six-page report. This handbook explains the actual implementation and includes original code appendices, interview preparation and exercises.')
p('99,441 placed orders | 93,358 purchasing customers | 16 SQL views | 49 DAX measures','h2')
p('Native Power BI report authored; Windows Desktop runtime acceptance not yet performed. The browser preview is separate from native Power BI.')
p('Contents','h1')
for x in ['1–6  Problem framing, architecture, Python, SQL, Power Query/DAX and verified findings','7  Technical interview questions with answers','8–9  Practical exercises and verified resume bullets','Appendix A  Complete SQL schema, views and analyst queries','Appendix B  Python ETL and source intake code','Appendix C  All Power Query import scripts','Appendix D  Complete 49-measure DAX catalog + acceptance queries']:
 p(x)
story.append(PageBreak())
study=(ROOT/'learning/STUDY_GUIDE.md').read_text()
start,end=study.split('## 7. Interview questions and answers',1)
md(start)
section('7. Technical interview preparation')
qa=[line.split('|',1) for line in (ROOT/'learning/INTERVIEW_QA.tsv').read_text().splitlines() if line.strip()]
assert len(qa)>=60
for i,(q,a) in enumerate(qa,1):p(f'{i:02d}. {q}','h2');p(a)
section('8. Practice and career preparation')
md(end)
section('Appendix A / SQL source')
for f in ('sql/schema/warehouse.sql','sql/analytics/views.sql','sql/analytics/example_queries.sql'):
 p(f,'h2'); code((ROOT/f).read_text())
section('Appendix B / Python source')
for f in ('src/retailiq/source_contract.py','scripts/check_sources.py','scripts/run_etl.py'):
 p(f,'h2');code((ROOT/f).read_text())
section('Appendix C / Power Query source')
for f in sorted((ROOT/'powerbi/power_query').glob('*.m')):
 p(f.name,'h2');code(f.read_text())
section('Appendix D / DAX catalog')
md((ROOT/'powerbi/dax/MEASURES.md').read_text())
section('DAX acceptance queries')
for f in sorted((ROOT/'powerbi/dax').glob('Validate_*.dax')):
 p(f.name,'h2');code(f.read_text())
def footer(c,d):
 w,h=A4;c.setStrokeColor(colors.HexColor('#c9d5de'));c.line(41,h-31,w-41,h-31);c.setFont('Helvetica-Bold',8);c.setFillColor(colors.HexColor('#087f82'));c.drawString(41,h-24,'RETAILIQ  /  PROJECT HANDBOOK');c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#41536a'));c.drawString(41,23,'Independent educational project | Olist, CC BY-NC-SA 4.0');c.drawRightString(w-41,23,str(d.page))
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(output, 'Q&A:',len(qa), 'bytes:',output.stat().st_size)
