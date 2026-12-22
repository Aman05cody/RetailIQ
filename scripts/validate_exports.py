"""Independent standard-library reconciliation of raw CSVs vs serialized exports."""
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import argparse,csv,json
ROOT=Path(__file__).resolve().parents[1]

def rows(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)

def minor(value):
    return int(Decimal(value)*100)

def validate(raw,processed,expected):
    orders={r["order_id"]:r["order_status"] for r in rows(raw/"olist_orders_dataset.csv")}
    i=defaultdict(lambda:[0,0,0]); p=defaultdict(lambda:[0,0])
    for r in rows(raw/"olist_order_items_dataset.csv"):
        a=i[r["order_id"]]; a[0]+=1; a[1]+=minor(r["price"]); a[2]+=minor(r["freight_value"])
    for r in rows(raw/"olist_order_payments_dataset.csv"):
        a=p[r["order_id"]]; a[0]+=1; a[1]+=minor(r["payment_value"])
    counts={}
    for name,count in expected["output_rows"].items():
        counts[name]=sum(1 for _ in rows(processed/(name+".csv")))
        if counts[name]!=count: raise ValueError(f"CSV count mismatch {name}")
    seen=set()
    for r in rows(processed/"fact_order.csv"):
        key=r["order_id"]; assert key not in seen and key in orders
        seen.add(key); assert orders[key]==r["order_status"]
        a=i.get(key); b=p.get(key)
        expected_fields={"item_count":str(a[0] if a else 0),"merchandise_cents":str(a[1]) if a else "",
                         "freight_cents":str(a[2]) if a else "","payment_count":str(b[0] if b else 0),
                         "payment_cents":str(b[1]) if b else ""}
        assert all(r[k]==v for k,v in expected_fields.items()),f"Order totals differ: {key}"
    assert seen==set(orders)
    totals={}
    for label,scope in [("all",None),("delivered","delivered")]:
        for name,child,offset in [("merchandise",i,1),("freight",i,2),("payments",p,1)]:
            amount=sum(v[offset] for k,v in child.items() if scope is None or orders[k]==scope)
            key=f"{name}_{label}"
            assert amount==expected["reconciliation"][key]["order_cents"]
            totals[key]=amount
    return {"status":"PASS","raw_orders_checked":len(seen),"csv_rows":counts,"independent_decimal_cents":totals,"per_order_discrepancies":0}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-dir",type=Path,default=ROOT/"data/raw")
    ap.add_argument("--processed-dir",type=Path,default=ROOT/"data/processed")
    ap.add_argument("--report-dir",type=Path,default=ROOT/"reports/generated")
    a=ap.parse_args()
    result=validate(a.raw_dir,a.processed_dir,json.loads((a.report_dir/"data_quality.json").read_text()))
    (a.report_dir/"csv_validation.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
