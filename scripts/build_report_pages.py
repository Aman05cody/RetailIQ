"""Author documented PBIR visual/page definitions. Does not render Power BI Desktop."""
from pathlib import Path
import json,hashlib,sys,shutil
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"powerbi"))
from model_spec import TABLES,MEASURES
P=ROOT/"powerbi/RetailIQ/RetailIQ.Report/definition/pages"
SCHEMA="https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
WIDTH,HEIGHT=1440,900
PAGES=[("Executive","Executive Overview","Executive"),("Sales","Sales and Revenue Analytics","Sales"),("Customers","Customer Intelligence and RFM","Customers"),("Cohorts","Cohort Retention","Cohorts"),("Products","Product and Category Analytics","Products"),("Logistics","Logistics and Customer Satisfaction","Logistics")]
HOME={m["name"]:m["table"] for m in MEASURES}
def uid(*parts):return hashlib.sha1("/".join(parts).encode()).hexdigest()[:20]
def dump(path,data):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def lit(v):
    if isinstance(v,bool):v="true" if v else "false"
    elif isinstance(v,int):v=str(v)+"D"
    else:v="'"+v.replace("'","''")+"'"
    return {"expr":{"Literal":{"Value":v}}}
def fill(c):return {"solid":{"color":lit(c)}}
def obj(**props):return [{"properties":props}]
def field(table,col,kind="Column"):
    return {kind:{"Expression":{"SourceRef":{"Entity":table}},"Property":col}}
def col(t,c,label=None):return (t,c,"Column",label or c.replace("_"," ").title())
def measure(n,label=None):return (HOME[n],n,"Measure",label or n)
def projection(f,active=False):
    t,c,k,label=f
    v={"field":field(t,c,k),"queryRef":t+"."+c,"nativeQueryRef":label}
    if active:v["active"]=True
    return v
def categorical_filter(t,c,values):
    f=field(t,c)
    source={"Column":{"Expression":{"SourceRef":{"Source":"d"}},"Property":c}}
    vals=[[lit(v)["expr"]] for v in values]
    return {"name":uid(t,c,str(values)),"field":f,"type":"Categorical","filter":{"Version":2,"From":[{"Name":"d","Entity":t,"Type":0}],"Where":[{"Condition":{"In":{"Expressions":[source],"Values":vals}}}]}}
def container_title(title):
    return {"title":obj(show=lit(True),text=lit(title),fontColor=fill("#152337"),fontSize=lit(13)),
            "background":obj(show=lit(True),color=fill("#FFFFFF"),transparency=lit(0)),
            "border":obj(show=lit(True),color=fill("#E2E8F0"),radius=lit(14)),
            "padding":obj(top=lit(13),bottom=lit(13),left=lit(13),right=lit(13)),
            "subTitle":obj(show=lit(False))}
MANIFEST=[]
class Page:
    def __init__(self,key,title,subtitle,scope,hidden=False):
        self.key=key;self.title=title;self.scope=scope;self.visuals=[]; self.names={}; self.interactions=[]
        self.meta={"$schema":SCHEMA+"page/2.1.0/schema.json","name":key,"displayName":title,"displayOption":"FitToPage","width":WIDTH,"height":HEIGHT,
                   "objects":{"background":obj(color=fill("#111D2D"),transparency=lit(0))}}
        if hidden:self.meta["visibility"]="HiddenInViewMode"
        self.text("Brand","RetailIQ.",24,23,192,44,25,"#68DAC8")
        self.text("BrandSubtitle","Marketplace analytics",24,70,192,26,12,"#B8C7D9")
        self.text("NavLabel","REPORTS",24,118,192,24,11,"#B8C7D9")
        self.text("Heading",title,240,23,1176,48,28,"#FFFFFF")
        if not hidden:
            for i,(target,_,label) in enumerate(PAGES):self.button("nav_"+target,label,24,152+i*53,192,43,target=target,active=target==key)
        else:self.button("back","Back to products",24,152,192,43,back=True)
        self.text("SidebarSource","Olist Marketplace\nBrazil | 2016–2018\nHistorical dataset",24,742,192,90,13,"#B8C7D9")
        self.text("Scope",subtitle,240,81,1176,35,13,"#B8C7D9")
        if scope=="transaction":
            # Restrict date slicers/report canvas to observed purchase months (still preserve partial edge months).
            months=pd.read_csv(ROOT/"reports/phase3/v_monthly_sales.csv").month_start.str[:7].tolist()
            self.meta["filterConfig"]={"filters":[categorical_filter("dim_date","year_month",months)]}
    def add(self,key,typ,title,x,y,w,h,roles=None,sort=None,filters=None,objects=None,vco=None):
        # Convert report body from full-width Phase 5 coordinates to a 192px navigation rail.
        # Navigation and headings are already positioned explicitly.
        if key not in ("Brand","BrandSubtitle","NavLabel","SidebarSource","Heading","Scope","back") and not key.startswith("nav_"):
            right=round(240+(x+w-24)*1176/1392)
            x=round(240+(x-24)*1176/1392)
            w=right-x
            y-=24
        name=uid(self.key,key);self.names[key]=name
        visual={"visualType":typ,"drillFilterOtherVisuals":True}
        if roles:
            visual["query"]={"queryState":{role:{"projections":[projection(f,role in ("Category","Rows","Columns")) for f in fs]} for role,fs in roles.items()}}
            if sort:
                f,direction=sort
                visual["query"]["sortDefinition"]={"sort":[{"field":field(f[0],f[1],f[2]),"direction":direction}],"isDefaultSort":False}
        if objects:visual["objects"]=objects
        if vco is not None:visual["visualContainerObjects"]=vco
        elif typ not in ("textbox","actionButton"):visual["visualContainerObjects"]=container_title(title)
        v={"$schema":SCHEMA+"visualContainer/2.7.0/schema.json","name":name,"position":{"x":x,"y":y,"width":w,"height":h,"z":len(self.visuals)*10,"tabOrder":len(self.visuals)*10},"visual":visual}
        if filters:v["filterConfig"]={"filters":filters}
        self.visuals.append(v)
        MANIFEST.append({"page":self.key,"visual":key,"id":name,"type":typ,"title":title,"x":x,"y":y,"width":w,"height":h,
                         "roles":{r:[{"table":f[0],"field":f[1],"kind":f[2],"label":f[3]} for f in fs] for r,fs in (roles or {}).items()},
                         "sort":None if not sort else {"field":sort[0][1],"direction":sort[1]},"scope":self.scope,
                         "navigation_target":None})
        return name
    def text(self,key,text,x,y,w,h,size=14,color="#152337"):
        self.add(key,"textbox",text,x,y,w,h,objects=obj_to_text(text,size,color),vco={"background":obj(show=lit(False)),"padding":obj(top=lit(0),left=lit(0),right=lit(0),bottom=lit(0))})
    def button(self,key,label,x,y,w,h,target=None,active=False,back=False):
        bg="#206F77" if active or back else "#24374A";fg="#FFFFFF" if active or back else "#D0DCE9"
        objs={"text":[{"properties":{"show":lit(True)}},{"selector":{"id":"default"},"properties":{"text":lit(label),"fontColor":fill(fg),"fontSize":lit(12),"horizontalAlignment":lit("center")}}],
              "fill":[{"properties":{"show":lit(True)}},{"selector":{"id":"default"},"properties":{"fillColor":fill(bg)}}],
              "outline":obj(show=lit(False)),"icon":obj(show=lit(False))}
        action={"show":lit(True),"type":lit("Back" if back else "PageNavigation")}
        if target:action["navigationSection"]=lit(target)
        self.add(key,"actionButton",label,x,y,w,h,objects=objs,vco={"visualLink":obj(**action)})
        MANIFEST[-1]["navigation_target"]=target or "Back"
    def slicer(self,key,title,f,x,w=300):
        self.add(key,"slicer",title,x,155,w,67,{"Values":[f]},objects={"data":obj(mode=lit("Dropdown")),"header":obj(show=lit(False))},vco=container_title(title))
    def cards(self,metrics):
        w=336
        for i,(key,label,m) in enumerate(metrics):
            self.add(key,"card",label,24+i*352,238,w,112,{"Values":[measure(m)]})
    def chart(self,key,title,typ,x,y,w,h,cat,ys,sort="desc",tips=None,filters=None):
        roles={"Category":[cat],"Y":[measure(m) for m in ys]}
        if tips:roles["Tooltips"]=[measure(m) for m in tips]
        s=(cat,"Ascending") if sort=="asc" else (measure(ys[0]),"Descending")
        self.add(key,typ,title,x,y,w,h,roles,sort=s,filters=filters)
    def table(self,key,title,x,y,w,h,fs,sort=None):
        self.add(key,"tableEx",title,x,y,w,h,{"Values":fs},sort=sort)
    def nofilter(self,source,targets):
        for target in targets:self.interactions.append({"source":self.names[source],"target":self.names[target],"type":"NoFilter"})
    def finish(self):
        if self.interactions:self.meta["visualInteractions"]=self.interactions
        dump(P/self.key/"page.json",self.meta)
        for v in self.visuals:dump(P/self.key/"visuals"/v["name"]/"visual.json",v)
def obj_to_text(t,size,color):
    return {"general":obj(paragraphs=[{"textRuns":[{"value":t,"textStyle":{"fontFamily":"Segoe UI Semibold" if size>=20 else "Segoe UI","fontSize":f"{size}px","color":color}}],"horizontalTextAlignment":"left"}])}

def common_slicers(p):
    p.slicer("month","Purchase month",col("dim_date","year_month"),24,344)
    p.slicer("state","Customer state",col("dim_customer","customer_state"),384,344)
def build():
    # Only replace pages authored by this phase; preserve unrelated user pages if ever present.
    for k in ["ModelVerification"]+[p[0] for p in PAGES]+["CategoryDetail"]:
        if (P/k).exists():shutil.rmtree(P/k)
    ym=col("dim_date","year_month","Month"); state=col("dim_customer","customer_state","State")
    category=col("dim_product","category_name","Category")
    seg=col("rfm_snapshot","segment","RFM segment")
    offset=col("cohort_retention","offset_month","Month offset")
    cohort=col("cohort_retention","first_month","First purchase month")
    delivery=col("fact_order","delivery_group","Delivery group")
    tender=col("fact_payment","payment_type","Method")
    comparable=[categorical_filter("dim_date","is_comparable_month",[True])]
    p=Page("Executive",PAGES[0][1],"Historical performance • all observed purchases • delivered merchandise value in BRL","transaction")
    common_slicers(p)
    p.cards([("sales","Delivered merchandise sales","Merchandise Sales"),("orders","Delivered orders","Delivered Orders"),("aov","Merchandise AOV","Average Order Value"),("ontime","Eligible on-time deliveries","On Time Delivery Rate")])
    p.chart("trend","Merchandise sales by purchase month","lineChart",24,370,900,330,ym,["Merchandise Sales"],"asc",["Delivered Orders","Average Order Value"])
    p.chart("regions","Merchandise sales by state","barChart",940,370,476,330,state,["Merchandise Sales"],tips=["Delivered Orders","On Time Delivery Rate"])
    p.table("summary","Operational KPI summary",24,716,1392,154,[measure("Placed Orders"),measure("Purchasing Customers"),measure("Repeat Purchase Rate"),measure("Cancellation Rate"),measure("Average Delivery Days"),measure("Average Review Score")])
    p.finish()
    p=Page("Sales",PAGES[1][1],"Merchandise and tender are distinct • growth only for comparable whole months","transaction")
    common_slicers(p)
    p.cards([("sales","Merchandise sales","Merchandise Sales"),("freight","Freight charged","Freight Charged"),("payments","Customer payments","Customer Payments"),("aov","Merchandise AOV","Average Order Value")])
    p.chart("trend","Comparable monthly sales and 3-month moving average","lineChart",24,370,900,295,ym,["Merchandise Sales","Merchandise 3M Moving Average"],"asc",["Delivered Orders","Average Order Value"],comparable)
    p.chart("payment","Tender value by payment method","barChart",940,370,476,295,tender,["Tender Value"],tips=["Orders Using Method","Payment Method Share"])
    p.chart("growth","Comparable monthly growth (MoM / YoY)","lineChart",24,681,900,189,ym,["Merchandise MoM Growth","Merchandise YoY Growth"],"asc",filters=comparable)
    p.table("payment_table","Tender breakdown",940,681,476,189,[tender,measure("Tender Value"),measure("Payment Method Share")],(measure("Tender Value"),"Descending"))
    p.nofilter("payment",["trend","growth","sales","freight","payments","aov"]);p.nofilter("payment_table",["trend","growth","sales","freight","payments","aov"])
    p.finish()
    p=Page("Customers",PAGES[2][1],"Transactional KPIs follow purchase/state filters • RFM snapshot fixed at 01 Sep 2018","transaction")
    common_slicers(p);p.slicer("segment","RFM segment (snapshot only)",seg,744,328)
    p.cards([("customers","Purchasing customers","Purchasing Customers"),("repeat","Repeat customers","Repeat Customers"),("repeat_rate","Repeat purchase rate","Repeat Purchase Rate"),("new","New observed customers","New Customers")])
    p.chart("newtrend","New customers by purchase month","lineChart",24,370,796,300,ym,["New Customers"],"asc",["Purchasing Customers","Repeat Customers"])
    p.chart("rfm","RFM customers by segment (fixed snapshot)","barChart",836,370,580,300,seg,["RFM Customers"],tips=["RFM Mean Recency","RFM Merchandise"])
    p.table("rfmtable","RFM snapshot detail — not filtered by transaction date or state",24,686,1392,184,[seg,measure("RFM Customers"),measure("RFM Delivered Orders"),measure("RFM Merchandise"),measure("RFM Mean Recency")],(measure("RFM Customers"),"Descending"))
    p.nofilter("rfm",["customers","repeat","repeat_rate","new","newtrend"]);p.nofilter("rfmtable",["customers","repeat","repeat_rate","new","newtrend"])
    p.finish()
    p=Page("Cohorts",PAGES[3][1],"Weighted repeat purchase retention • comparable acquisition cohorts • blank = unobserved","cohort")
    p.slicer("cohort_slicer","First observed purchase month",cohort,24,344)
    p.slicer("offset_slicer","Months since first purchase",offset,384,344)
    p.text("note","Select one offset for the three KPI cards. Month zero is 100% by definition.",744,166,672,50,14,"#B8C7D9")
    p.cards([("eligible","Eligible original cohort customers","Cohort Eligible Customers"),("active","Active cohort customers","Cohort Active Customers"),("retention","Weighted cohort retention","Cohort Retention Rate")])
    cfilters=[categorical_filter("cohort_retention","complete_cohort",[True])]
    p.add("matrix","pivotTable","Retention matrix by acquisition month × month offset",24,370,900,500,{"Rows":[cohort],"Columns":[offset],"Values":[measure("Cohort Retention Rate")]},filters=cfilters)
    # Offset zero intentionally omitted from chart; retain it in matrix.
    p.chart("retention_curve","Weighted retention curve (months 1–12)","lineChart",940,370,476,300,offset,["Cohort Retention Rate"],"asc",["Cohort Active Customers","Cohort Eligible Customers"],[categorical_filter("cohort_retention","offset_month",list(range(1,13)))])
    p.text("cohort_note","Cohorts must be observed long enough to reach the offset. Different denominators at each offset; do not add percentages across months.",940,686,476,120,15,"#B8C7D9")
    p.finish()
    p=Page("Products",PAGES[4][1],"Delivered item-grain sales • category and seller filters apply to item measures","transaction")
    common_slicers(p);p.slicer("category","Product category",category,744,328)
    p.cards([("items","Delivered items","Delivered Items"),("sales","Item merchandise sales","Item Merchandise Sales"),("freight","Item freight charged","Item Freight Charged"),("orders","Distinct item orders","Item Distinct Orders")])
    p.chart("category_chart","Categories ranked by merchandise sales","barChart",24,370,850,500,category,["Item Merchandise Sales"],tips=["Item Distinct Orders","Category Share","Category Cumulative Share"])
    p.table("pareto","Category rank and cumulative sales share",890,370,526,500,[category,measure("Item Merchandise Sales"),measure("Category Rank"),measure("Category Share"),measure("Category Cumulative Share")],(measure("Item Merchandise Sales"),"Descending"))
    p.finish()
    p=Page("Logistics",PAGES[5][1],"Delivered order-grain metrics • review association does not imply causation","transaction")
    common_slicers(p)
    p.cards([("ontime","On-time delivery rate","On Time Delivery Rate"),("late","Late delivered orders","Late Orders"),("days","Mean delivery days","Average Delivery Days"),("rating","Mean review score","Average Review Score")])
    p.chart("rating_chart","Review score by delivery group","columnChart",24,370,690,300,delivery,["Average Review Score"],tips=["Reviewed Orders","Low Review Rate"])
    p.chart("duration","Mean delivery duration by group","columnChart",730,370,686,300,delivery,["Average Delivery Days"],tips=["Delivery Duration Eligible Orders","Delivered Orders"])
    p.table("by_state","Delivery and satisfaction by customer state",24,686,1392,184,[state,measure("Delivered Orders"),measure("On Time Delivery Rate"),measure("Average Delivery Days"),measure("Average Review Score"),measure("Low Review Rate")],(measure("Delivered Orders"),"Descending"))
    p.finish()
    p=Page("CategoryDetail","Category Detail","Drillthrough from the Products category visual • delivered item grain","detail",True)
    f=field("dim_product","category_name")
    fname="Filter"+uid("categorydrill")
    p.meta["filterConfig"]={"filters":[{"name":fname,"field":f,"type":"Categorical","howCreated":"Drillthrough"}]}
    p.meta["pageBinding"]={"name":"Pod","type":"Drillthrough","parameters":[{"name":"Param_"+fname,"boundFilter":fname,"fieldExpr":f}]}
    common_slicers(p)
    p.cards([("sales","Item merchandise sales","Item Merchandise Sales"),("items","Delivered items","Delivered Items"),("orders","Distinct item orders","Item Distinct Orders")])
    p.chart("trend","Selected category sales by month","lineChart",24,370,1392,245,ym,["Item Merchandise Sales"],"asc")
    p.table("products","Product detail",24,631,1392,239,[col("dim_product","product_id","Product ID"),category,measure("Delivered Items"),measure("Item Merchandise Sales"),measure("Item Distinct Orders")],(measure("Item Merchandise Sales"),"Descending"))
    p.finish()
    dump(P/"pages.json",{"$schema":SCHEMA+"pagesMetadata/1.0.0/schema.json","pageOrder":[x[0] for x in PAGES]+["CategoryDetail"],"activePageName":"Executive"})
    dump(ROOT/"powerbi/report_layout.json",{"canvas":{"width":WIDTH,"height":HEIGHT},"pages":[{"id":k,"title":t,"visible":True} for k,t,_ in PAGES]+[{"id":"CategoryDetail","title":"Category Detail","visible":False}],"visuals":MANIFEST})
    print("Authored",len(PAGES),"main pages, one drillthrough page and",len(MANIFEST),"visual definitions.")
if __name__=="__main__":build()
