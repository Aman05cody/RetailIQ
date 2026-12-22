"""Phase 2: immutable raw CSV -> validated dimensional CSVs + auditable quality reports."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
import time
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from retailiq.source_contract import SOURCE_FILES
from check_sources import inspect_sources

SOURCE_NAMES = {
    "orders":"olist_orders_dataset.csv", "customers":"olist_customers_dataset.csv",
    "items":"olist_order_items_dataset.csv", "payments":"olist_order_payments_dataset.csv",
    "reviews":"olist_order_reviews_dataset.csv", "products":"olist_products_dataset.csv",
    "sellers":"olist_sellers_dataset.csv", "geo":"olist_geolocation_dataset.csv",
    "categories":"product_category_name_translation.csv",
}
KEYS = {
    "orders":["order_id"], "customers":["customer_id"], "items":["order_id","order_item_id"],
    "payments":["order_id","payment_sequential"], "reviews":["review_id"],
    "products":["product_id"], "sellers":["seller_id"], "geo":["geolocation_zip_code_prefix"],
    "categories":["product_category_name"],
}
DATES = {"orders":["order_purchase_timestamp","order_approved_at","order_delivered_carrier_date",
                   "order_delivered_customer_date","order_estimated_delivery_date"],
         "items":["shipping_limit_date"], "reviews":["review_creation_date","review_answer_timestamp"]}
TABLE_KEYS = {
    "dim_date":["date_key"], "dim_customer":["customer_id"], "dim_product":["product_id"],
    "dim_seller":["seller_id"], "fact_order":["order_id"],
    "fact_item":["order_id","order_item_id"], "fact_payment":["order_id","payment_sequential"],
    "fact_review":["review_row_id"]
}

def assert_check(condition, description):
    if not condition:
        raise ValueError(description)

def cents(series: pd.Series) -> pd.Series:
    """Exact cents after validating source has no fractional-cent or invalid values."""
    numeric = pd.to_numeric(series, errors="coerce")
    scaled = numeric * 100
    assert_check(bool(numeric.notna().all() and np.isfinite(numeric).all() and (numeric >= 0).all()
                      and np.isclose(scaled, np.rint(scaled), atol=1e-6, rtol=0).all()), "Invalid nonnegative BRL cents")
    return scaled.round().astype("int64")

def date_key(series):
    return series.dt.strftime("%Y%m%d").astype("Int64")

def read_sources(raw):
    frames = {}
    for name, filename in SOURCE_NAMES.items():
        # Keep postal prefixes as strings (including leading zero padding).
        zipcols = {"customers":"customer_zip_code_prefix", "sellers":"seller_zip_code_prefix", "geo":"geolocation_zip_code_prefix"}
        kwargs = {"dtype": {zipcols[name]: "string"}} if name in zipcols else {}
        frames[name] = pd.read_csv(raw / filename, **kwargs)
    return frames

def profile(frames):
    output = {}
    for name,d in frames.items():
        key=KEYS[name]
        output[name] = {
            "rows":len(d), "columns":len(d.columns), "types":{k:str(v) for k,v in d.dtypes.items()},
            "missing":{k:int(v) for k,v in d.isna().sum().items()},
            "exact_duplicate_rows":int(d.duplicated().sum()),
            "candidate_key":key, "duplicate_candidate_key_rows":int(d.duplicated(key).sum()),
            "null_candidate_key_rows":int(d[key].isna().any(axis=1).sum()),
        }
    return output

def build(frames):
    p=profile(frames)
    dq={"source_profile":p, "invalid_values":{}, "foreign_key_orphans":{}, "notes":[], "checks":{}}
    inv=dq["invalid_values"]
    for name in KEYS.keys()-{"geo","reviews"}:
        assert_check(p[name]["duplicate_candidate_key_rows"]==0 and p[name]["null_candidate_key_rows"]==0,
                     f"Unexpected invalid key in {name}")
    for name,cols in DATES.items():
        for col in cols:
            original=frames[name][col]
            converted=pd.to_datetime(original,errors="coerce",format="mixed")
            inv[f"{name}.{col}.unparseable"]=int((original.notna() & converted.isna()).sum())
            assert_check(inv[f"{name}.{col}.unparseable"]==0,f"Invalid timestamps in {name}.{col}")
            frames[name][col]=converted

    o=frames["orders"]; c=frames["customers"]; i=frames["items"]; pay=frames["payments"]
    r=frames["reviews"]; prod=frames["products"]; sel=frames["sellers"]; geo=frames["geo"]; tr=frames["categories"]
    assert_check(o.order_purchase_timestamp.notna().all(),"Missing order purchase timestamp")
    for label,left,right,col in [("order_customer",o,c,"customer_id"),("item_order",i,o,"order_id"),
                                 ("item_product",i,prod,"product_id"),("item_seller",i,sel,"seller_id"),
                                 ("payment_order",pay,o,"order_id"),("review_order",r,o,"order_id")]:
        count=int((~left[col].isin(right[col]) | left[col].isna()).sum())
        dq["foreign_key_orphans"][label]=count
        assert_check(count==0,f"Orphan in {label}")
    for name,d,columns in [("items",i,["price","freight_value"]),("payments",pay,["payment_value"])]:
        for col in columns:
            num=pd.to_numeric(d[col],errors="coerce")
            inv[f"{name}.{col}.invalid"]=int((num.isna()|~np.isfinite(num)|(num<0)|~np.isclose(num*100,np.rint(num*100),atol=1e-6,rtol=0)).sum())
            d[col+"_cents"]=cents(d[col])
    for name,d,col,minval in [("items",i,"order_item_id",1),("payments",pay,"payment_sequential",1),
                               ("payments",pay,"payment_installments",0)]:
        n=pd.to_numeric(d[col],errors="coerce")
        count=int((n.isna()|(n<minval)|(n%1!=0)).sum())
        inv[f"{name}.{col}.invalid"]=count
        assert_check(count==0,f"Invalid {name}.{col}")
    inv["payments.zero_value"]=int((pay.payment_value_cents==0).sum())
    inv["payments.zero_installments"]=int((pay.payment_installments==0).sum())
    inv["payments.undefined_type"]=int((pay.payment_type=="not_defined").sum())
    inv["reviews.invalid_score"]=int((~r.review_score.isin([1,2,3,4,5])).sum())
    assert_check(inv["reviews.invalid_score"]==0,"Unexpected invalid review score")
    inv["geo.coordinates_outside_world"]=int((~geo.geolocation_lat.between(-90,90)|~geo.geolocation_lng.between(-180,180)).sum())
    inv["geo.exact_duplicates_not_exported"]=p["geo"]["exact_duplicate_rows"]
    inv["geo.repeated_prefix_rows_not_exported"]=p["geo"]["duplicate_candidate_key_rows"]
    for d,col in [(c,"customer_zip_code_prefix"),(sel,"seller_zip_code_prefix"),(geo,"geolocation_zip_code_prefix")]:
        inv[f"{col}.invalid"]=int((~d[col].str.fullmatch(r"\d{1,5}",na=False)).sum())
        assert_check(inv[f"{col}.invalid"]==0,f"Invalid {col}")
        d[col]=d[col].str.zfill(5)
    for col in ["product_weight_g","product_length_cm","product_height_cm","product_width_cm","product_name_lenght","product_description_lenght","product_photos_qty"]:
        invalid=prod[col].notna() & (prod[col]<0)
        inv[f"products.{col}.negative"]=int(invalid.sum())
        prod.loc[invalid,col]=np.nan
    valid_status={"delivered","shipped","canceled","unavailable","invoiced","processing","created","approved"}
    inv["orders.unknown_status"]=int((~o.order_status.isin(valid_status)).sum())
    assert_check(inv["orders.unknown_status"]==0,"Unrecognized order status")

    dc=c.copy()
    assert_check(dc.customer_unique_id.notna().all(),"Missing stable customer identity")
    ds=sel.copy()
    dp=prod.merge(tr,on="product_category_name",how="left",validate="many_to_one")
    inv["products.missing_category"]=int(dp.product_category_name.isna().sum())
    inv["products.untranslated_nonmissing_category"]=int((dp.product_category_name.notna()&dp.product_category_name_english.isna()).sum())
    dp["category_name"]=dp.product_category_name_english.fillna(dp.product_category_name).fillna("Unknown")
    dp=dp.rename(columns={"product_name_lenght":"product_name_length","product_description_lenght":"product_description_length"})
    dp=dp[["product_id","product_category_name","category_name","product_name_length","product_description_length",
           "product_photos_qty","product_weight_g","product_length_cm","product_height_cm","product_width_cm"]]
    # Calendar spans all source date roles; complete purchase months strictly inside observed boundary months.
    all_dates=pd.concat([frames[k][col] for k,cols in DATES.items() for col in cols]).dropna()
    lo=o.order_purchase_timestamp.min(); hi=o.order_purchase_timestamp.max()
    dates=pd.date_range(f"{all_dates.min().year}-01-01",f"{all_dates.max().year}-12-31")
    dd=pd.DataFrame({"calendar_date":dates})
    dd["date_key"]=date_key(dd.calendar_date)
    dd["year"]=dates.year; dd["quarter"]=dates.quarter; dd["month"]=dates.month
    dd["month_start"]=dates.to_period("M").start_time
    dd["year_month"]=dates.strftime("%Y-%m")
    dd["is_complete_purchase_month"]=(dates.to_period("M")>lo.to_period("M")) & (dates.to_period("M")<hi.to_period("M"))
    dd=dd[["date_key","calendar_date","year","quarter","month","month_start","year_month","is_complete_purchase_month"]]
    dq["purchase_range"]={"min":str(lo),"max":str(hi),"complete_month_rule":"exclude first and last observed purchase months; internal months assumed observable, not proof of complete source coverage"}
    fo=o.copy()
    fo["purchase_date_key"]=date_key(fo.order_purchase_timestamp)
    fo["delivered_date_key"]=date_key(fo.order_delivered_customer_date)
    fo["estimated_date_key"]=date_key(fo.order_estimated_delivery_date)
    fo["is_delivered"]=fo.order_status.eq("delivered")
    # Derive fact_order totals from each child separately. Never join detail-to-detail.
    ig=i.groupby("order_id",sort=False).agg(item_count=("order_item_id","size"), merchandise_cents=("price_cents","sum"), freight_cents=("freight_value_cents","sum")).reset_index()
    pg=pay.groupby("order_id",sort=False).agg(payment_count=("payment_sequential","size"), payment_cents=("payment_value_cents","sum")).reset_index()
    # Source review identifiers are not unique. Preserve all observations by source row ordinal.
    fr=r[["review_id","order_id","review_score","review_creation_date","review_answer_timestamp"]].copy()
    fr.insert(0,"review_row_id",np.arange(1,len(fr)+1))
    latest=fr.sort_values(["review_answer_timestamp","review_creation_date","review_id","review_row_id"],na_position="first").drop_duplicates("order_id",keep="last")
    latest=latest[["order_id","review_row_id","review_score"]].rename(columns={"review_row_id":"representative_review_row_id"})
    fo=fo.merge(ig,on="order_id",how="left",validate="one_to_one").merge(pg,on="order_id",how="left",validate="one_to_one").merge(latest,on="order_id",how="left",validate="one_to_one")
    for col in ["item_count","payment_count","merchandise_cents","freight_cents","payment_cents","representative_review_row_id","review_score"]:
        fo[col]=fo[col].astype("Int64")
    fo["item_count"]=fo.item_count.fillna(0); fo["payment_count"]=fo.payment_count.fillna(0)
    duration=(fo.order_delivered_customer_date-fo.order_purchase_timestamp).dt.total_seconds()/86400
    valid=fo.is_delivered & duration.ge(0) & fo.order_estimated_delivery_date.notna()
    fo["delivery_days"]=duration.where(fo.is_delivered & duration.ge(0))
    fo["on_time"]= (fo.order_delivered_customer_date.dt.normalize()<=fo.order_estimated_delivery_date.dt.normalize()).astype("boolean").where(valid)
    inv["orders.delivered_missing_items"]=int((fo.is_delivered & fo.item_count.eq(0)).sum())
    inv["orders.delivered_missing_payments"]=int((fo.is_delivered & fo.payment_count.eq(0)).sum())
    inv["orders.delivered_missing_delivery_date"]=int((fo.is_delivered & fo.order_delivered_customer_date.isna()).sum())
    inv["orders.delivered_negative_delivery_duration"]=int((fo.is_delivered & duration.lt(0)).sum())
    inv["orders.delivery_before_purchase_all_statuses"]=int(duration.lt(0).sum())
    inv["orders.approval_before_purchase"]=int((fo.order_approved_at<fo.order_purchase_timestamp).sum())
    inv["orders.carrier_before_purchase"]=int((fo.order_delivered_carrier_date<fo.order_purchase_timestamp).sum())
    inv["orders.customer_delivery_before_carrier"]=int((fo.order_delivered_customer_date<fo.order_delivered_carrier_date).sum())
    inv["reviews.multiple_per_order_extra_rows"]=int(r.order_id.duplicated().sum())
    inv["reviews.missing_id"]=int(r.review_id.isna().sum())
    assert_check(inv["reviews.missing_id"]==0,"Missing source review ID")
    base=fo[["order_id","customer_id","purchase_date_key","order_status","is_delivered"]]
    fi=i[["order_id","order_item_id","product_id","seller_id","shipping_limit_date","price_cents","freight_value_cents"]].merge(base,on="order_id",validate="many_to_one")
    fp=pay[["order_id","payment_sequential","payment_type","payment_installments","payment_value_cents"]].merge(base,on="order_id",validate="many_to_one")
    fr=fr.merge(base,on="order_id",validate="many_to_one")
    # Count mismatch independently; absence is not zero money.
    both=fo.merchandise_cents.notna()&fo.payment_cents.notna()
    inv["orders.payment_vs_item_plus_freight_nonzero_difference"]=int((both & (fo.payment_cents != fo.merchandise_cents+fo.freight_cents)).sum())
    dq["notes"]=[
        "Geolocation is profiled but not exported: repeated postal prefixes would multiply rows. Customer/seller city and state retained.",
        "No review comment text exported; retain all review observations with source ordinal, choose one latest review per order using timestamp, creation, ID and ordinal ties.",
        "Missing monetary totals preserved as null; valid zero amounts retained. Payment mismatch reported but not corrected; tender and merchandise have distinct grains.",
        "Missing category translated to Unknown; untranslated categories keep source name. Negative physical attributes set null.",
        "No rows silently dropped. Structural key or money errors fail intake; missing lifecycle timestamps retained and excluded from affected delivery metrics.",
    ]
    tables={"dim_date":dd,"dim_customer":dc,"dim_product":dp,"dim_seller":ds,"fact_order":fo,"fact_item":fi,"fact_payment":fp,"fact_review":fr}
    for name,table in tables.items():
        key=TABLE_KEYS[name]
        assert_check(not table[key].isna().any().any() and not table.duplicated(key).any(),f"Invalid output key {name}")
        dq["checks"][name+"_primary_key"]="PASS"
    for name, raw_name in [("fact_order","orders"),("fact_item","items"),("fact_payment","payments"),("fact_review","reviews"),("dim_customer","customers"),("dim_product","products"),("dim_seller","sellers")]:
        assert_check(len(tables[name])==len(frames[raw_name]),f"Row loss {name}")
        dq["checks"][name+"_row_preservation"]="PASS"
    for name, df, col, target, targetcol in [
        ("order_customer",fo,"customer_id",dc,"customer_id"),("item_product",fi,"product_id",dp,"product_id"),
        ("item_seller",fi,"seller_id",ds,"seller_id")]+[
        (f"{name}_order",df,"order_id",fo,"order_id") for name,df in [("item",fi),("payment",fp),("review",fr)]]+[
        (f"{name}_date",df,"purchase_date_key",dd,"date_key") for name,df in [("order",fo),("item",fi),("payment",fp),("review",fr)]]:
        assert_check(df[col].isin(target[targetcol]).all(),f"Missing FK {name}")
        dq["checks"][name+"_fk"]="PASS"
    for col in ["delivered_date_key","estimated_date_key"]:
        assert_check(fo[col].dropna().isin(dd.date_key).all(),f"Missing FK {col}")
        dq["checks"][col+"_fk"]="PASS"
    reconciliation={}
    for name,col,child,child_col in [("merchandise","merchandise_cents",fi,"price_cents"),
                                      ("freight","freight_cents",fi,"freight_value_cents"),
                                      ("payments","payment_cents",fp,"payment_value_cents")]:
        for label,mask,childmask in [("all",np.ones(len(fo),dtype=bool),np.ones(len(child),dtype=bool)),
                                      ("delivered",fo.is_delivered,child.is_delivered)]:
            a=int(fo.loc[mask,col].sum()); b=int(child.loc[childmask,child_col].sum())
            assert_check(a==b,f"Money reconciliation failed: {name} {label}")
            reconciliation[f"{name}_{label}"]={"order_cents":a,"detail_cents":b,"difference_cents":a-b}
    dq["reconciliation"]=reconciliation
    dq["output_rows"]={k:len(v) for k,v in tables.items()}
    dq["checks"]["monetary_reconciliation"]="PASS"
    return tables,dq

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-dir",type=Path,default=ROOT/"data/raw")
    ap.add_argument("--output-dir",type=Path,default=ROOT/"data/processed")
    ap.add_argument("--report-dir",type=Path,default=ROOT/"reports/generated")
    a=ap.parse_args()
    start=time.perf_counter()
    intake=inspect_sources(a.raw_dir)
    assert_check(intake["ready"],"Source intake failed; run scripts/check_sources.py")
    frames=read_sources(a.raw_dir)
    tables,dq=build(frames)
    a.output_dir.mkdir(parents=True,exist_ok=True); a.report_dir.mkdir(parents=True,exist_ok=True)
    for name,df in tables.items():
        df.to_csv(a.output_dir/f"{name}.csv",index=False,date_format="%Y-%m-%d %H:%M:%S")
    dq["elapsed_seconds"]=round(time.perf_counter()-start,3)
    dq["source_sha256"]={f["file"]:f["sha256"] for f in intake["files"]}
    (a.report_dir/"data_quality.json").write_text(json.dumps(dq,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"source_rows":{k:v["rows"] for k,v in dq["source_profile"].items()},
                      "output_rows":dq["output_rows"],"reconciliations":dq["reconciliation"],
                      "checks_passed":len(dq["checks"]),"elapsed_seconds":dq["elapsed_seconds"]},indent=2))
if __name__=="__main__": main()
