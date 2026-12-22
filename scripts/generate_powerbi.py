"""Generate a text-format PBIP/TMSL semantic model and one blank PBIR page."""
import json,sys,uuid,csv
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"powerbi"))
from model_spec import TABLES,RELATIONSHIPS,MEASURES
BASE="https://developer.microsoft.com/json-schemas/fabric"
PB=ROOT/"powerbi"; PROJECT=PB/"RetailIQ"
SM=PROJECT/"RetailIQ.SemanticModel"; REPORT=PROJECT/"RetailIQ.Report"
PARAM="RetailIQDataFolder"
DEFAULT_FOLDER=r"C:\RetailIQ\data\powerbi_import"
DT={"text":"string","int":"int64","date":"dateTime","datetime":"dateTime","decimal":"double","bool":"boolean"}
M_TYPE={"text":"type text","int":"Int64.Type","date":"type date","datetime":"type datetime","decimal":"type number","bool":"type logical"}

def dump(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text+"\n",encoding="utf-8")
def uid(text):return str(uuid.uuid5(uuid.NAMESPACE_URL,"https://retailiq.local/"+text))

def query_m(table,columns):
    headers=", ".join(f'"{k}"' for k in columns)
    normal_types=", ".join(f'{{"{k}", {M_TYPE[v]}}}' for k,v in columns.items() if v!="bool")
    bool_trans=", ".join(f'{{"{k}", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}}' for k,v in columns.items() if v=="bool")
    return f'''let
    Source = Csv.Document(File.Contents({PARAM} & "\\" & "{table}.csv"), [Delimiter=",", Columns={len(columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {{{headers}}},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: {table}",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{{normal_types}}}, "en-US"),
    Result = {f'Table.TransformColumns(Typed, {{{bool_trans}}})' if bool_trans else 'Typed'}
in
    Result'''

def hidden(table,col):
    # keep order_id, customer_unique_id, product_id and seller_id available for drillthrough where useful.
    if col.endswith("_cents") or col.endswith("_date_key") or col in ("date_key","year_month_sort","is_complete_purchase_month","representative_review_row_id"):
        return True
    return col in ("is_delivered","is_first_purchase","on_time","retention_rate","active_customers","cohort_size")

def build():
    parameter=f'"{DEFAULT_FOLDER}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
    write(PB/"power_query"/"RetailIQDataFolder.m",parameter)
    tables=[]
    for name,cols in TABLES.items():
        m=query_m(name,cols);write(PB/"power_query"/(name+".m"),m)
        definitions=[]
        for col,kind in cols.items():
            c={"name":col,"dataType":DT[kind],"sourceColumn":col,"summarizeBy":"none","lineageTag":uid(name+"/"+col)}
            if hidden(name,col):c["isHidden"]=True
            if kind=="date":c["formatString"]="yyyy-MM-dd"
            if kind=="datetime":c["formatString"]="yyyy-MM-dd HH:mm:ss"
            if kind=="int":c["formatString"]="#,0"
            if name=="dim_date" and col=="calendar_date":c["isKey"]=True
            if name=="dim_date" and col=="year_month":c["sortByColumn"]="year_month_sort"
            if name=="dim_date" and col=="month_label":c["sortByColumn"]="month"
            definitions.append(c)
        table={"name":name,"lineageTag":uid(name),"columns":definitions,
               "partitions":[{"name":name,"mode":"import","source":{"type":"m","expression":m.splitlines()}}]}
        if name=="dim_date":table["dataCategory"]="Time"
        measures=[]
        for measure in MEASURES:
            if measure["table"]==name:
                measures.append({k:v for k,v in measure.items() if k!="table"}|{"lineageTag":uid(name+"/measure/"+measure["name"])})
        if measures:table["measures"]=measures
        tables.append(table)
    relationships=[{"name":uid("/".join([a,b,c,d])),"fromTable":a,"fromColumn":b,"toTable":c,"toColumn":d,
                    "fromCardinality":"many","toCardinality":"one","crossFilteringBehavior":"oneDirection","isActive":active}
                   for a,b,c,d,active in RELATIONSHIPS]
    model={"name":"RetailIQ","compatibilityLevel":1601,"model":{"culture":"en-US","sourceQueryCulture":"en-US",
        "defaultPowerBIDataSourceVersion":"powerBI_V3","discourageImplicitMeasures":True,
        "tables":tables,"relationships":relationships,"expressions":[{"name":PARAM,"kind":"m","expression":parameter}],
        "annotations":[{"name":"PBI_QueryOrder","value":json.dumps([PARAM]+list(TABLES))},{"name":"__PBI_TimeIntelligenceEnabled","value":"0"}]}}
    dump(SM/"model.bim",model)
    dump(SM/"definition.pbism",{"$schema":BASE+"/item/semanticModel/definitionProperties/1.0.0/schema.json","version":"4.2","settings":{"qnaEnabled":False}})
    dump(PROJECT/"RetailIQ.pbip",{"$schema":BASE+"/pbip/pbipProperties/1.0.0/schema.json","version":"1.0",
          "artifacts":[{"report":{"path":"RetailIQ.Report"}}],"settings":{"enableAutoRecovery":True}})
    dump(REPORT/"definition.pbir",{"$schema":BASE+"/item/report/definitionProperties/2.0.0/schema.json","version":"4.0",
          "datasetReference":{"byPath":{"path":"../RetailIQ.SemanticModel"}}})
    dump(REPORT/"definition/version.json",{"$schema":BASE+"/item/report/definition/versionMetadata/1.0.0/schema.json","version":"2.0.0"})
    dump(REPORT/"definition/report.json",{"$schema":BASE+"/item/report/definition/report/3.0.0/schema.json","themeCollection":{}})
    dump(REPORT/"definition/pages/pages.json",{"$schema":BASE+"/item/report/definition/pagesMetadata/1.0.0/schema.json","pageOrder":["ModelVerification"],"activePageName":"ModelVerification"})
    dump(REPORT/"definition/pages/ModelVerification/page.json",{"$schema":BASE+"/item/report/definition/page/2.0.0/schema.json","name":"ModelVerification","displayName":"Model verification","displayOption":"FitToPage","height":720,"width":1280})
    theme={"name":"RetailIQ | Midnight & Tide","dataColors":["#168491","#6577CF","#E29A5C","#9EACC0","#8B73BD","#35A58F","#C76881","#2D92BA"],
            "background":"#F3F5F9","foreground":"#152337","tableAccent":"#168491",
            "good":"#15803D","neutral":"#E29A5C","bad":"#B91C1C",
            "textClasses":{"title":{"fontFace":"Segoe UI Semibold","fontSize":14,"color":"#152337"},
                           "label":{"fontFace":"Segoe UI","fontSize":11,"color":"#68768B"},
                           "callout":{"fontFace":"Segoe UI Semibold","fontSize":28,"color":"#152337"},
                           "header":{"fontFace":"Segoe UI Semibold","fontSize":12,"color":"#152337"}}}
    dump(PB/"theme"/"RetailIQ.theme.json",theme)
    # Measure reference: can be copied individually to manual model fallback.
    write(PB/"dax"/"MEASURES.md","# DAX measure catalog\n\n"+ "\n\n".join(
       f'### {m["name"]}\nHome: `{m["table"]}` | Folder: {m["displayFolder"]} | Format: `{m["formatString"]}`\n\n{m["description"]}\n\n```dax\n{m["name"]} =\n{m["expression"]}\n```' for m in MEASURES))
    dump(PB/"relationships.json",[dict(from_table=a,from_column=b,to_table=c,to_column=d,cardinality="many-to-one",direction="single dimension to fact",active=active) for a,b,c,d,active in RELATIONSHIPS])
    generate_checks()

def generate_checks():
    ref=ROOT/"reports/phase3"
    e=pd.read_csv(ref/"v_executive.csv").iloc[0]
    cases=[]
    def test(label,expected,expr,tol=0):
        cases.append((label,expected,expr,tol))
    for key,measure in [("placed_orders","Placed Orders"),("delivered_orders","Delivered Orders"),("canceled_orders","Canceled Orders"),("unavailable_orders","Unavailable Orders"),("purchasing_customers","Purchasing Customers"),("repeat_customers","Repeat Customers"),("on_time_eligible_orders","On Time Eligible Orders"),("on_time_orders","On Time Orders"),("reviewed_orders","Reviewed Orders"),("delivery_eligible_orders","Delivery Duration Eligible Orders")]:
        test(measure,int(e[key]),f"[{measure}]")
    for key,measure in [("merchandise_cents","Merchandise Sales"),("freight_cents","Freight Charged"),("payment_cents","Customer Payments"),("aov_cents","Average Order Value")]:
        test(measure,float(e[key])/100,f"[{measure}]",0.000001)
    for key,measure in [("repeat_rate","Repeat Purchase Rate"),("cancellation_rate","Cancellation Rate"),("on_time_rate","On Time Delivery Rate"),("avg_review_score","Average Review Score"),("avg_delivery_days","Average Delivery Days")]:
        test(measure,float(e[key]),f"[{measure}]",0.0000001)
    test("Item revenue equals order grain",float(e.merchandise_cents)/100,"[Item Merchandise Sales]",0.000001)
    test("Tender equals order grain",float(e.payment_cents)/100,"[Tender Value]",0.000001)
    test("New customers total",int(e.purchasing_customers),"[New Customers]")
    test("Late Orders",int(e.on_time_eligible_orders-e.on_time_orders),"[Late Orders]")
    test("Unknown-dated deliveries",int(e.delivered_orders-e.on_time_eligible_orders),'CALCULATE([Delivered Orders], \'fact_order\'[delivery_group] = "Unknown delivery")')
    test("RFM Customers",93358,"[RFM Customers]")
    for r in pd.read_csv(ref/"v_rfm_segments.csv").itertuples():
        test("RFM "+r.segment,int(r.customers),f'CALCULATE([RFM Customers], \'rfm_snapshot\'[segment] = "{r.segment}")')
    c=pd.read_csv(ref/"v_cohort_retention.csv")
    for offset in (0,1,3,6,12,23):
        sub=c[(c.offset_month==offset)&(c.complete_cohort=="t")&(c.observed=="t")&(c.comparable_activity_month=="t")]
        expected=float(sub.active_customers.sum()/sub.cohort_size.sum()) if len(sub) else None
        test(f"Cohort month {offset} retention",expected,f"CALCULATE([Cohort Retention Rate], 'cohort_retention'[offset_month] = {offset})",1e-7)
    test("Cohort multi-offset blank",None,"[Cohort Retention Rate]")
    month=pd.read_csv(ref/"v_monthly_sales.csv")
    for r in month.itertuples():
        yr,mo,_=map(int,r.month_start.split("-"))
        for key,meas,scale,tol in [("merchandise_cents","Merchandise Sales",100,1e-6),("mom_growth","Merchandise MoM Growth",1,1e-7),("yoy_growth","Merchandise YoY Growth",1,1e-7),("moving_avg_3m_cents","Merchandise 3M Moving Average",100,1e-6)]:
            val=getattr(r,key)
            # Sales are blank for absent delivered rows in DAX; distinguish observed zero in SQL for these edge months.
            if key=="merchandise_cents" and int(r.delivered_orders)==0: value=None
            else: value=float(val)/scale if pd.notna(val) else None
            test(f"{r.month_start[:7]} {meas}",value,f"CALCULATE([{meas}], 'dim_date'[month_start] = DATE({yr},{mo},1))",tol)
    for y in (2016,2017,2018):test(f"{y} annual YoY suppressed",None,f"CALCULATE([Merchandise Annual YoY Growth], 'dim_date'[year] = {y})")
    for r in pd.read_csv(ref/"v_delivery_satisfaction.csv").itertuples():
        test(r.delivery_group+" review score",float(r.avg_review_score),f'CALCULATE([Average Review Score], \'fact_order\'[delivery_group] = "{r.delivery_group}")',1e-7)
    # Test filter propagation into item / payment measures, not across fact grains.
    for r in pd.read_csv(ref/"v_category_performance.csv").head(5).itertuples():
        test("Category "+r.category_name,float(r.merchandise_cents)/100,f'CALCULATE([Item Merchandise Sales], \'dim_product\'[category_name] = "{r.category_name}")',1e-6)
    for r in pd.read_csv(ref/"v_payment_mix.csv").itertuples():
        test("Tender "+r.payment_type,float(r.payment_cents)/100,f'CALCULATE([Tender Value], \'fact_payment\'[payment_type] = "{r.payment_type}")',1e-6)
    # Break into 30-row chunks to keep queries manageable in Desktop.
    expected_dir=PB/"dax"; expected_dir.mkdir(exist_ok=True)
    with (expected_dir/"validation_expected.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["Check","Expected","Tolerance"]);w.writerows((n,v,t) for n,v,_,t in cases)
    for j in range(0,len(cases),30):
        rows=[]
        for n,v,expr,tol in cases[j:j+30]:
            val="BLANK()" if v is None else repr(v)
            rows.append(f'ROW("Check", "{n}", "Expected", {val}, "Actual", {expr}, "Tolerance", {tol})')
        query='EVALUATE\nVAR checks = UNION(\n    '+',\n    '.join(rows)+'\n)\nRETURN ADDCOLUMNS(checks, "Status", IF(ISBLANK([Expected]), IF(ISBLANK([Actual]), "PASS", "FAIL"), IF(NOT ISBLANK([Actual]) && ABS([Actual]-[Expected]) <= [Tolerance], "PASS", "FAIL")))\nORDER BY [Check]'
        name=f"Validate_{j//30+1:02}.dax"
        write(PB/"dax"/name,query);write(SM/"DAXQueries"/name,query)
    print("Validation cases:",len(cases))

if __name__=="__main__":build();print("Generated",len(TABLES),"tables,",len(RELATIONSHIPS),"relationships,",len(MEASURES),"measures.")
