"""Atomically load dedicated RetailIQ schema; no credentials printed."""
import argparse
import csv
import json
from pathlib import Path
import os
import psycopg
from psycopg import sql
from dotenv import load_dotenv

ROOT=Path(__file__).resolve().parents[1]
TABLES=("dim_date","dim_customer","dim_product","dim_seller","fact_order","fact_item","fact_payment","fact_review")

def load(conn, folder, expected, replace=False):
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SELECT version()")
            version=cur.fetchone()[0]
            cur.execute("SELECT to_regclass('retailiq.fact_order')")
            exists=cur.fetchone()[0] is not None
            if exists:
                if not replace:
                    raise ValueError("RetailIQ warehouse already exists; use --replace to explicitly replace its eight tables.")
                # No CASCADE: future dependent analytics views cause safe rollback rather than loss.
                cur.execute("ALTER TABLE retailiq.fact_order DROP CONSTRAINT representative_review_fk")
                for name in reversed(TABLES):
                    cur.execute(sql.SQL("DROP TABLE retailiq.{}").format(sql.Identifier(name)))
            cur.execute((ROOT/"sql/schema/warehouse.sql").read_text())
            counts={}
            for name in TABLES:
                with (folder/f"{name}.csv").open(encoding="utf-8",newline="") as f:
                    headers=next(csv.reader(f))
                    cmd=sql.SQL("COPY retailiq.{} ({}) FROM STDIN WITH (FORMAT CSV, HEADER true)").format(
                        sql.Identifier(name),sql.SQL(", ").join(map(sql.Identifier,headers)))
                    f.seek(0)
                    with cur.copy(cmd) as copy:
                        while chunk:=f.read(1024*1024):
                            copy.write(chunk)
                cur.execute(sql.SQL("SELECT count(*) FROM retailiq.{}").format(sql.Identifier(name)))
                counts[name]=cur.fetchone()[0]
                if counts[name]!=expected["output_rows"][name]:
                    raise ValueError(f"Count mismatch: {name}")
            cur.execute("SET CONSTRAINTS ALL IMMEDIATE")
            recon={}
            for metric, order_col, detail, detail_col in (
                ("merchandise","merchandise_cents","fact_item","price_cents"),
                ("freight","freight_cents","fact_item","freight_value_cents"),
                ("payments","payment_cents","fact_payment","payment_value_cents")):
                for scope,condition in [("all",""),("delivered"," WHERE is_delivered")]:
                    cur.execute(sql.SQL("SELECT coalesce(sum({}),0) FROM retailiq.fact_order"+condition).format(sql.Identifier(order_col)))
                    a=int(cur.fetchone()[0])
                    cur.execute(sql.SQL("SELECT coalesce(sum({}),0) FROM retailiq.{}"+condition).format(sql.Identifier(detail_col),sql.Identifier(detail)))
                    b=int(cur.fetchone()[0])
                    key=f"{metric}_{scope}"
                    if a!=b or a!=expected["reconciliation"][key]["order_cents"]:
                        raise ValueError(f"SQL reconciliation mismatch: {key}")
                    recon[key]={"order_cents":a,"detail_cents":b,"difference_cents":a-b}
            # Per-order independent reconciliation catches offsetting monetary errors and missing children.
            cur.execute("""
                WITH i AS (SELECT order_id,count(*) n,sum(price_cents) s,sum(freight_value_cents) f FROM retailiq.fact_item GROUP BY order_id),
                     p AS (SELECT order_id,count(*) n,sum(payment_value_cents) s FROM retailiq.fact_payment GROUP BY order_id)
                SELECT count(*) FROM retailiq.fact_order o LEFT JOIN i USING(order_id) LEFT JOIN p USING(order_id)
                WHERE o.item_count IS DISTINCT FROM coalesce(i.n,0) OR o.payment_count IS DISTINCT FROM coalesce(p.n,0)
                OR o.merchandise_cents IS DISTINCT FROM i.s OR o.freight_cents IS DISTINCT FROM i.f
                OR o.payment_cents IS DISTINCT FROM p.s
            """)
            mismatches=cur.fetchone()[0]
            if mismatches: raise ValueError(f"{mismatches} order-level mismatches")
            for table in TABLES:
                cur.execute(sql.SQL("ANALYZE retailiq.{}").format(sql.Identifier(table)))
    return {"server_version":version,"table_counts":counts,"reconciliations":recon,
            "order_level_mismatches":mismatches,"status":"PASS (transaction committed)"}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--processed-dir",type=Path,default=ROOT/"data/processed")
    ap.add_argument("--quality-report",type=Path,default=ROOT/"reports/generated/data_quality.json")
    ap.add_argument("--output",type=Path,default=ROOT/"reports/generated/postgres_validation.json")
    ap.add_argument("--replace",action="store_true")
    args=ap.parse_args()
    load_dotenv(ROOT/".env")
    expected=json.loads(args.quality_report.read_text())
    with psycopg.connect(os.environ.get("DATABASE_URL",""),autocommit=True) as conn:
        report=load(conn,args.processed_dir,expected,args.replace)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
