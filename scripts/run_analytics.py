"""Run Phase 3 views and export CSVs via standard PostgreSQL, or Linux single-user mode."""
import argparse,csv,json,os,re,subprocess,tempfile,time
from pathlib import Path
from load_postgres import ROOT,TABLES
from verify_postgres_standalone import literal

EXPORTS={
 "v_executive":None,"v_monthly_sales":"month_start","v_annual_sales":"year",
 "v_customer_rfm":"customer_unique_id","v_rfm_segments":"segment",
 "v_cohort_retention":"first_month, offset_month","v_category_performance":"sales_rank",
 "v_product_performance":"product_id","v_region_performance":"customer_state",
 "v_delivery_satisfaction":"delivery_group","v_review_delay_correlation":None,
 "v_payment_mix":"payment_type","v_order_status":"order_status",
}

def source_statements(path):
    # SQL files deliberately avoid semicolons within strings or procedural blocks.
    text=" ".join(line.strip() for line in path.read_text().splitlines() if not line.lstrip().startswith("--"))
    return [s.strip()+";" for s in text.split(";") if s.strip()]

def select(view,order):
    return f"SELECT * FROM retailiq.{view}"+(f" ORDER BY {order}" if order else "")

def standalone(out):
    import pgserver
    bin_dir=Path(pgserver.__file__).parent/"pginstall/bin"
    def backend(datadir,statements):
        process=subprocess.run([str(bin_dir/"postgres"),"--single","-D",str(datadir),"postgres"],
                               input="\n".join(statements)+"\n",capture_output=True,text=True,timeout=300)
        log=process.stdout+process.stderr
        if process.returncode or re.search(r"\b(?:ERROR|FATAL|PANIC):",log):
            raise RuntimeError(log[-10000:])
        return log
    with tempfile.TemporaryDirectory(prefix="retailiq-analytics-") as tmp:
        datadir=Path(tmp)/"db"
        init=subprocess.run([str(bin_dir/"initdb"),"-D",str(datadir),"--no-locale","--encoding=UTF8","--auth=trust"],capture_output=True,text=True)
        if init.returncode: raise RuntimeError(init.stderr)
        stmts=["BEGIN;"]+source_statements(ROOT/"sql/schema/warehouse.sql")
        for table in TABLES:
            path=ROOT/"data/processed"/f"{table}.csv"
            with path.open(newline="",encoding="utf-8") as f: headers=next(csv.reader(f))
            stmts.append(f"COPY retailiq.{table} ({','.join(headers)}) FROM {literal(path)} WITH (FORMAT CSV, HEADER true);")
        stmts+=["SET CONSTRAINTS ALL IMMEDIATE;","COMMIT;"]
        backend(datadir,stmts)
        queries=["BEGIN;"]+source_statements(ROOT/"sql/analytics/views.sql")+["COMMIT;"]
        queries.extend(f"COPY ({select(view,order)}) TO {literal(out/(view+'.csv'))} WITH (FORMAT CSV, HEADER true);" for view,order in EXPORTS.items())
        log=backend(datadir,queries)
        (out/"postgres.log").write_text(log)
    return subprocess.check_output([str(bin_dir/"postgres"),"--version"],text=True).strip()

def network(out):
    import psycopg
    from dotenv import load_dotenv
    load_dotenv(ROOT/".env")
    with psycopg.connect(os.environ.get("DATABASE_URL",""),autocommit=True) as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SELECT version()"); version=cur.fetchone()[0]
                cur.execute((ROOT/"sql/analytics/views.sql").read_text())
        with conn.cursor() as cur:
            for view,order in EXPORTS.items():
                with cur.copy(f"COPY ({select(view,order)}) TO STDOUT WITH (FORMAT CSV, HEADER true)") as copy:
                    with (out/(view+".csv")).open("wb") as target:
                        for data in copy: target.write(data)
    return version

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--standalone",action="store_true")
    p.add_argument("--out",type=Path,default=ROOT/"reports/generated/analytics")
    a=p.parse_args(); out=a.out.resolve(); out.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    version=standalone(out) if a.standalone else network(out)
    result={"engine":version,"mode":"standalone" if a.standalone else "network",
            "elapsed_seconds":round(time.perf_counter()-start,3),"exports":{}}
    for view in EXPORTS:
        with (out/(view+".csv")).open(newline="",encoding="utf-8") as f:
            result["exports"][view]=sum(1 for _ in csv.DictReader(f))
    (out/"sql_run.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
