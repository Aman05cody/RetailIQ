"""Linux-only verification using real PostgreSQL single-user mode, no server socket.
Install pgserver==0.1.4 for its bundled executable; normal Windows uses load_postgres.py.
"""
from pathlib import Path
import csv,json,subprocess,tempfile,re
import pgserver
from load_postgres import ROOT,TABLES

def literal(value):
    return "'" + str(value).replace("'","''") + "'"

def run():
    quality=json.loads((ROOT/"reports/generated/data_quality.json").read_text())
    bin_dir=Path(pgserver.__file__).parent/"pginstall/bin"
    version=subprocess.check_output([str(bin_dir/"postgres"),"--version"],text=True).strip()
    with tempfile.TemporaryDirectory(prefix="retailiq-standalone-") as tmp:
        datadir=Path(tmp)/"db"
        init=subprocess.run([str(bin_dir/"initdb"),"-D",str(datadir),"--no-locale","--encoding=UTF8","--auth=trust"],capture_output=True,text=True)
        if init.returncode: raise RuntimeError(init.stderr)
        # One SQL statement per line in single-user mode.
        schema=(ROOT/"sql/schema/warehouse.sql").read_text()
        schema=" ".join(line.strip() for line in schema.splitlines() if not line.lstrip().startswith("--"))
        statements=["BEGIN;"]+[s.strip()+";" for s in schema.split(";") if s.strip()]
        for name in TABLES:
            path=ROOT/"data/processed"/f"{name}.csv"
            with path.open(encoding="utf-8",newline="") as f: headers=next(csv.reader(f))
            statements.append(f"COPY retailiq.{name} ({','.join(headers)}) FROM {literal(path)} WITH (FORMAT CSV, HEADER true);")
        statements+=["SET CONSTRAINTS ALL IMMEDIATE;","COMMIT;"]
        for name,count in quality["output_rows"].items():
            statements.append(f"DO $$ BEGIN IF (SELECT count(*) FROM retailiq.{name}) <> {count} THEN RAISE EXCEPTION 'COUNT {name}'; END IF; END $$;")
        for metric,order_col,detail,detail_col in (("merchandise","merchandise_cents","fact_item","price_cents"),("freight","freight_cents","fact_item","freight_value_cents"),("payments","payment_cents","fact_payment","payment_value_cents")):
            for scope,cond in [("all",""),("delivered"," WHERE is_delivered")]:
                amount=quality["reconciliation"][f"{metric}_{scope}"]["order_cents"]
                statements.append(f"DO $$ BEGIN IF (SELECT coalesce(sum({order_col}),0) FROM retailiq.fact_order{cond}) <> {amount} OR (SELECT coalesce(sum({detail_col}),0) FROM retailiq.{detail}{cond}) <> {amount} THEN RAISE EXCEPTION 'RECON {metric}_{scope}'; END IF; END $$;")
        statements.append("""DO $$ BEGIN IF EXISTS (WITH i AS (SELECT order_id,count(*) n,sum(price_cents) s,sum(freight_value_cents) f FROM retailiq.fact_item GROUP BY order_id), p AS (SELECT order_id,count(*) n,sum(payment_value_cents) s FROM retailiq.fact_payment GROUP BY order_id) SELECT 1 FROM retailiq.fact_order o LEFT JOIN i USING(order_id) LEFT JOIN p USING(order_id) WHERE o.item_count IS DISTINCT FROM coalesce(i.n,0) OR o.payment_count IS DISTINCT FROM coalesce(p.n,0) OR o.merchandise_cents IS DISTINCT FROM i.s OR o.freight_cents IS DISTINCT FROM i.f OR o.payment_cents IS DISTINCT FROM p.s) THEN RAISE EXCEPTION 'ORDER LEVEL MISMATCH'; END IF; END $$;""")
        statements.append("SELECT 'RETAILIQ_DATABASE_VALIDATED' AS verification;")
        process=subprocess.run([str(bin_dir/"postgres"),"--single","-D",str(datadir),"postgres"],input="\n".join(statements)+"\n",capture_output=True,text=True,timeout=180)
        log=process.stdout+process.stderr
        (ROOT/"reports/generated/postgres_standalone.log").write_text(log)
        if process.returncode or re.search(r"\b(?:ERROR|FATAL|PANIC):",log) or "RETAILIQ_DATABASE_VALIDATED" not in log:
            raise RuntimeError(log[-6000:])
        # Verify committed data in a fresh process, not just one transaction.
        verify=subprocess.run([str(bin_dir/"postgres"),"--single","-D",str(datadir),"postgres"],input="\n".join(statements[-(len(quality["output_rows"])+6+2):])+"\n",capture_output=True,text=True,timeout=120)
        vlog=verify.stdout+verify.stderr
        if verify.returncode or re.search(r"\b(?:ERROR|FATAL|PANIC):",vlog) or "RETAILIQ_DATABASE_VALIDATED" not in vlog:
            raise RuntimeError(vlog[-6000:])
        report={"server_version":version,"mode":"single-user PostgreSQL (no network socket)","status":"PASS",
                "checks":"8 table counts, 6 order/detail sum procedures, per-order reconciliation, all deferred constraints; fresh-process checks after commit",
                "table_counts":quality["output_rows"],"reconciliations":quality["reconciliation"],
                "order_level_mismatches":0,"network_loader_test":"BLOCKED - sandbox socket permission",
                "persistent_database":"temporary test cluster deleted after verification"}
        (ROOT/"reports/generated/postgres_validation.json").write_text(json.dumps(report,indent=2)+"\n")
        print(json.dumps(report,indent=2))

if __name__=="__main__":run()
