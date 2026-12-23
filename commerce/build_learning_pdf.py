from pathlib import Path
import sys,html,textwrap
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,Preformatted
from PIL import Image as PIL
import fitz
ROOT=Path(__file__).resolve().parent;OUT=Path(sys.argv[1]); BASE=Path(sys.argv[2]); TEMP=OUT.with_name("commerce_supplement.tmp.pdf")
st=getSampleStyleSheet();st["Title"].fontSize=28;st["Title"].leading=33;st["Title"].textColor=colors.HexColor("#15283b");st["Heading1"].textColor=colors.HexColor("#0b8581");st["BodyText"].fontSize=10;st["BodyText"].leading=15
st.add(ParagraphStyle("CodeSmall",fontName="Courier",fontSize=7.4,leading=9.5,textColor=colors.HexColor("#182c3e")))
S=[]
def p(t,style="BodyText"):S.append(Paragraph(html.escape(t),st[style]));S.append(Spacer(1,7))
def grid(rows):
 a=Table([[Paragraph(html.escape(str(x)),st["BodyText"]) for x in row] for row in rows],colWidths=[145,350],repeatRows=1)
 a.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#d8ebea")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f0f5f6")]),("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]));S.append(a);S.append(Spacer(1,12))
def pre(code):
 lines=[]
 for i,line in enumerate(code.splitlines(),1):
  chunks=textwrap.wrap(line,width=103,replace_whitespace=False,drop_whitespace=False) or [""]
  lines += [f"{i:03d} {chunks[0]}"]+["    "+x for x in chunks[1:]]
 for i in range(0,len(lines),44):S.append(Preformatted("\n".join(lines[i:i+44]),st["CodeSmall"]));S.append(Spacer(1,8))
def screenshot(fn):
 path=ROOT/"reports/screenshots"/fn
 with PIL.open(path) as im:w,h=im.size
 ww=min(495,620*w/h);S.append(Image(str(path),width=ww,height=ww*h/w));S.append(Spacer(1,8))
p("RETAILIQ / COMMERCE + BI","Heading2");p("Full-stack project masterclass","Title");p("Aman Prasad Bari | December 2026")
p("Operational storefront and administration plus preserved historical Olist BI. Local implementation and tests verified; public commerce deployment and native Windows Power BI acceptance pending.")
grid([["Implementation","Verified scope"],["11 PostgreSQL tables","36 REST operations / 29 paths"],["12 synthetic products","4 categories and generated illustrative assets"],["6 PostgreSQL API test groups","Concurrent last-unit checkout passed"],["13 real browser journey checks","7 local browser screenshots"],["150 interview questions","40 full-stack questions + original 110 historical BI questions"]])
p("How to study","Heading1");p("Start with architecture and table grains. Reproduce the setup. Read checkout in main.py, compare SQL operational reporting against the historical warehouse, and practice the exercises. Explain what is and is not verified.")
S.append(PageBreak());p("1. Architecture and entity relationships","Heading1")
grid([["Layer","Responsibility"],["Next.js / TypeScript","Static export; React state, API calls, responsive storefront/account/admin"],["FastAPI + Pydantic","Authentication, typed inputs, authorization and HTTP errors"],["SQLAlchemy + Alembic","Parameterized SQL, connection pool, transaction and revision history"],["Operational DB","11 commerce-prefixed tables, synthetic INR data"],["Historical DB","Olist BRL data, preserved ETL/SQL, six analytics pages and 49 DAX measures"]])
p("Data flow","Heading2");p("Browser → REST API → FastAPI → SQLAlchemy transaction → isolated PostgreSQL. API reporting aggregates feed admin. Intelligence navigation opens the separate Olist dashboard.")
grid([["Entity","Relationships"],["users","sessions, addresses, orders and inventory actors; cart and wishlist via composite keys"],["categories","one-to-many products"],["products","one-to-many order items, cart and wishlist, movements"],["orders","one-to-many order items and status events; immutable address snapshot"]])
p("2. Checkout walkthrough","Heading1")
for a in ["Register with fictional identity; server hashes the password using Argon2 and issues a random opaque session token.","Search is database-backed. The API builds SQL filters, count, sort and offset/limit. Cart upsert uses user/product key.","Checkout locks the customer row, looks up the idempotency key, validates owned address and cart.","Lock products in ascending ID order. Reject inactive/insufficient stock. Use current server price in integer paise.","Insert order, item snapshots, inventory movement and status history, deduct stock and clear cart atomically.","Retry with the same key returns the same order. A cancelled order restores stock once, with an order lock."]:
 p(a)
p("Concurrency example","Heading2");p("One last unit remains. Two customers attempt checkout. The transaction acquiring the product lock first deducts stock and commits; second transaction reads zero and returns 409. The actual PostgreSQL 16.2 test observed one 201 and one 409.")
p("Operational KPI definitions","Heading2");p("Booked merchandise = SUM(order.total_cents) for noncancelled orders; delivered value = delivered only; purchasing customers = COUNT(DISTINCT user_id). Product/category grouping occurs at item grain. No profit, tax, or real payment implied. Browser demo created one fictional INR 8,999 order, confirmed by admin, persisted after API restart.")
S.append(PageBreak())
for fn,label in [("Storefront_Dark.png","Storefront: Midnight & Tide"),("Storefront_Mobile.png","390px mobile storefront"),("Admin_Overview.png","Operational admin metrics"),("Checkout.png","Checkout with fictional address"),("Order_Confirmation.png","Order confirmation")]:
 p(label,"Heading1");screenshot(fn);p("Actual local Chromium screenshot with FastAPI and PostgreSQL; not production or native Power BI.");S.append(PageBreak())
p("3. Setup, architecture and deployment notes","Heading1")
for line in (ROOT/"README.md").read_text().splitlines():
 if line.startswith(chr(96)*3) or " -->" in line or " ||--" in line or line.startswith(("flowchart","erDiagram")):continue
 if line.startswith("#"):p(line.strip("# "),"Heading2")
 elif line.strip():p(line)
S.append(PageBreak());p("4. Practical exercises","Heading1")
for a in ["Add a new catalog filter, write tests checking returned IDs and pagination.","Reconcile order totals against SUM(unit_cents * quantity), grouped by order ID; explain why joining order totals to items inflates values.","Test two simultaneous requests from the same customer and idempotency key; assert the same order ID.","Change product price after checkout; verify the stored item snapshot remains unchanged.","Design a password reset with one-time token, expiration and session revocation.","Explain an operational warehouse ETL schema that does not contaminate Olist.","Attempt access to another customer's order and explain why API checks are mandatory.","Practice new isolated free deployment, TLS, CORS, cold starts and restart persistence."]:
 p("- "+a)
p("5. Full-stack interview questions (40 additional)","Heading1")
for line in (ROOT/"INTERVIEW_EXTENSION.md").read_text().splitlines():
 if " | " in line:
  q,a=line.split(" | ",1);p(q,"Heading2");p(a)
S.append(PageBreak());p("6. Source code and walkthrough","Heading1");p("Actual code follows. Full executable files including frontend styling and tests are in ZIP. Code is wrapped for reading.")
for file in ["api/db.py","api/migrations/versions/0001_operational.py","api/main.py","tests/test_api.py"]:
 p(file,"Heading2");pre((ROOT/file).read_text());S.append(PageBreak())
p("Frontend implementation","Heading1");p("React state tracks view, token, products and filters. Effects call REST and update results; stale search results are ignored by cleanup. API helper sets bearer headers and throws on HTTP failure. Checkout sends address ID and stable Idempotency-Key, never a browser total. Full TSX and CSS included in learning ZIP.")
pre((ROOT/"store/next.config.ts").read_text())
src=(ROOT/"store/app/page.tsx").read_text();pre(src[src.index(" const api=useCallback"):src.index(" const [mobileNav")])
p("Original historical BI masterclass follows","Heading1");p("67 pages with 110 original interview Q&A, unchanged ETL and SQL evidence, native Power BI setup. Prior deployment notes are historical; current commerce remains locally verified, production pending.")
def footer(canvas,doc):
 canvas.saveState();canvas.setStrokeColor(colors.HexColor("#d4e2e6"));canvas.line(43,805,552,805);canvas.setFont("Helvetica",8);canvas.setFillColor(colors.HexColor("#0b8581"));canvas.drawString(43,814,"RETAILIQ / COMMERCE STUDY COMPANION");canvas.setFillColor(colors.HexColor("#5d7181"));canvas.drawString(43,26,"Synthetic demo data | historical BI preserved");canvas.drawRightString(552,26,str(doc.page));canvas.restoreState()
SimpleDocTemplate(str(TEMP),pagesize=A4,leftMargin=43,rightMargin=43,topMargin=52,bottomMargin=40,title="RetailIQ Full-stack Commerce Masterclass").build(S,onFirstPage=footer,onLaterPages=footer)
d=fitz.open(TEMP);old=fitz.open(BASE);count=len(d);d.insert_pdf(old);d.save(OUT,garbage=4,deflate=True);d.close();old.close();TEMP.unlink()
d=fitz.open(OUT)
for page in d:
 assert page.get_text().strip()
 for im in page.get_images():
  for rect in page.get_image_rects(im[0]):assert page.rect.contains(rect),(page.number,rect)
print("Pages:",len(d),"commerce supplement:",count,"historical:",len(d)-count)
d[0].get_pixmap().save("/tmp/retail-commerce-master-cover.png")
d[3].get_pixmap().save("/tmp/retail-commerce-master-screenshot.png")
