"""Build local, Power BI-compatible import CSVs without requiring PostgreSQL.
Optional --download obtains the pinned publisher archive if absent. Never commits data.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys,tempfile,urllib.request,zipfile
import pandas as pd
from validate_analytics import calculate,validate
from check_sources import inspect_sources
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw"; PROCESSED=ROOT/"data/processed"
TARGET=ROOT/"data/powerbi_import"
REFERENCE=ROOT/"reports/phase3"
FILES=["dim_date","dim_customer","dim_product","dim_seller","fact_order","fact_item","fact_payment","fact_review"]
KEYS={"dim_date":["date_key"],"dim_customer":["customer_id"],"dim_product":["product_id"],"dim_seller":["seller_id"],
      "fact_order":["order_id"],"fact_item":["order_id","order_item_id"],"fact_payment":["order_id","payment_sequential"],
      "fact_review":["review_row_id"],"rfm_snapshot":["customer_unique_id"],"cohort_retention":["first_month","offset_month"]}

def download():
    from retailiq.source_contract import SOURCE_FILES
    url="https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce"
    manifest=json.loads((ROOT/"docs/source_manifest.json").read_text())
    with tempfile.TemporaryDirectory() as t:
        zip_path=Path(t)/"olist.zip"
        req=urllib.request.Request(url,headers={"User-Agent":"RetailIQ educational reproducibility"})
        with urllib.request.urlopen(req,timeout=120) as r,zip_path.open("wb") as f: shutil.copyfileobj(r,f)
        with zip_path.open("rb") as f: sha=hashlib.file_digest(f,"sha256").hexdigest()
        if sha!=manifest["archive_sha256"]:raise ValueError("Archive differs from pinned source. Download the original dataset manually and verify the source manifest.")
        with zipfile.ZipFile(zip_path) as z:
            if z.testzip() is not None:raise ValueError("Corrupt dataset archive")
            RAW.mkdir(parents=True,exist_ok=True)
            for name in SOURCE_FILES:
                with z.open(name) as src,(RAW/name).open("wb") as dst:shutil.copyfileobj(src,dst)

def read(name):
    kwargs={"dtype":{"customer_zip_code_prefix":"string","seller_zip_code_prefix":"string"}} if name in ("dim_customer","dim_seller") else {}
    return pd.read_csv(PROCESSED/(name+".csv"),low_memory=False,**kwargs)

def ensure_inputs(download_flag,rebuild):
    if rebuild or not all((PROCESSED/(name+".csv")).exists() for name in FILES):
        intake=inspect_sources(RAW)
        if not intake["ready"]:
            if download_flag:download()
            else:raise ValueError("Source data missing. Run with --download or extract the nine CSVs to data/raw.")
        intake=inspect_sources(RAW)
        expected={f["file"]:f["sha256"] for f in json.loads((ROOT/"docs/source_manifest.json").read_text())["files"]}
        if not intake["ready"] or any(f["sha256"]!=expected[f["file"]] for f in intake["files"]):
            raise ValueError("Source intake differs from the pinned verified archive.")
        subprocess.run([sys.executable,str(ROOT/"scripts/run_etl.py")],check=True)
        subprocess.run([sys.executable,str(ROOT/"scripts/validate_exports.py")],check=True)

def build(out):
    tables={n:read(n) for n in FILES}
    dates=tables["dim_date"]
    date_month=pd.to_datetime(dates.month_start)
    dates["is_comparable_month"]=dates.is_complete_purchase_month & date_month.between("2017-01-01","2018-08-01")
    dates["year_month_sort"]=date_month.dt.year*100+date_month.dt.month
    dates["month_label"]=date_month.dt.strftime("%b")
    orders=tables["fact_order"].merge(tables["dim_customer"][["customer_id","customer_unique_id"]],on="customer_id",validate="many_to_one")
    orders["delivery_group"]=orders.on_time.map({True:"On time",False:"Late"}).fillna("Unknown delivery")
    purchase=pd.to_datetime(orders.order_purchase_timestamp)
    first=purchase.where(orders.is_delivered).groupby(orders.customer_unique_id).transform("min")
    orders["is_first_purchase"]=orders.is_delivered & purchase.eq(first)
    tables["fact_order"]=orders
    # Independent Python calculations validated against saved SQL aggregate outputs.
    results=calculate(PROCESSED)
    refs={k:v for k,v in results.items() if (REFERENCE/(k+".csv")).exists()}
    recon=validate(refs,REFERENCE)
    if any(v["status"]!="PASS" for v in recon.values()):raise ValueError(f"Reference reconciliation failed: {recon}")
    # RFM detail was fully reconciled with SQL in Phase 3; regenerate locally, compare segment counts/totals.
    tables["rfm_snapshot"]=results["v_customer_rfm"][["customer_unique_id","as_of_date","recency_days","frequency","monetary_cents","r_score","f_score","m_score","segment"]]
    tables["cohort_retention"]=results["v_cohort_retention"][["first_month","offset_month","activity_month","cohort_size","complete_cohort","observed","comparable_activity_month","active_customers","retention_rate"]]
    # Restore nullable integer cents, counts, keys and ratings after pandas CSV inference.
    for name,cols in {"fact_order":["delivered_date_key","estimated_date_key","merchandise_cents","freight_cents","payment_cents","representative_review_row_id","review_score"],
                      "cohort_retention":["active_customers"],"rfm_snapshot":["monetary_cents"],
                      "dim_product":["product_name_length","product_description_length","product_photos_qty"]}.items():
        for col in cols:tables[name][col]=tables[name][col].astype("Int64")
    # File export preserves grain and postal text. Date/timestamp fields serialized consistently.
    out.mkdir(parents=True,exist_ok=True)
    for name,d in tables.items():
        k=KEYS[name]
        assert not d[k].isna().any().any() and not d.duplicated(k).any(),f"Invalid PK: {name}"
        d.to_csv(out/(name+".csv"),index=False)
    fks=[]
    for t in ["fact_order","fact_item","fact_payment","fact_review"]:
        for col,parent,target in [("purchase_date_key","dim_date","date_key"),("customer_id","dim_customer","customer_id")]:
            assert tables[t][col].isin(tables[parent][target]).all(),(t,col)
            fks.append([t,col,parent,target])
    for col,parent in [("product_id","dim_product"),("seller_id","dim_seller")]:
        assert tables["fact_item"][col].isin(tables[parent][col]).all()
        fks.append(["fact_item",col,parent,col])
    for col in ["delivered_date_key","estimated_date_key"]:
        assert tables["fact_order"][col].dropna().isin(dates.date_key).all()
        fks.append(["fact_order",col,"dim_date","date_key"])
    # Confirm string prefixes survived and currency totals are preserved in BI CSV.
    for name,col in [("dim_customer","customer_zip_code_prefix"),("dim_seller","seller_zip_code_prefix")]:
        assert tables[name][col].str.fullmatch(r"\d{5}").all()
    check=pd.read_csv(out/"fact_order.csv")
    d=check[check.is_delivered]
    assert int(d.merchandise_cents.sum())==1322149811
    assert len(d)==96478 and d.customer_unique_id.nunique()==93358
    report={"status":"PASS","tables":{k:len(v) for k,v in tables.items()},
            "unique_grains":len(KEYS),"relationships_validated":len(fks),"foreign_keys":fks,
            "aggregate_reference_views":len(recon),"aggregate_reference_cells":sum(v["cells_compared"] for v in recon.values()),
            "aggregate_reconciliation":recon,"currency_cents":int(d.merchandise_cents.sum()),
            "note":"Python/static validation, not Power BI engine processing"}
    report_dir=ROOT/"reports/generated/powerbi";report_dir.mkdir(parents=True,exist_ok=True)
    (report_dir/"import_validation.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--download",action="store_true");p.add_argument("--rebuild",action="store_true")
    p.add_argument("--output",type=Path,default=TARGET)
    a=p.parse_args();ensure_inputs(a.download,a.rebuild);build(a.output)
if __name__=="__main__":main()
