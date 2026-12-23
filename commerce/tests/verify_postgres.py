"""Compile model DDL and run real PostgreSQL in single-user mode (no sockets)."""
import tempfile,subprocess,re,sys,json
from pathlib import Path
from sqlalchemy.schema import CreateTable,CreateIndex
from sqlalchemy.dialects import postgresql
import pgserver
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"api"))
from db import m
bin_dir=Path(pgserver.__file__).parent/"pginstall/bin"
version=subprocess.check_output([str(bin_dir/"postgres"),"--version"],text=True).strip()
with tempfile.TemporaryDirectory(prefix="retail-commerce-") as tmp:
    data=Path(tmp)/"db"
    subprocess.run([str(bin_dir/"initdb"),"-D",str(data),"--no-locale","--encoding=UTF8","--auth=trust"],check=True,capture_output=True)
    def run(stmts):
        p=subprocess.run([str(bin_dir/"postgres"),"--single","-D",str(data),"postgres"],input="\n".join(stmts)+"\n",text=True,capture_output=True,check=True)
        log=p.stdout+p.stderr
        if re.search(r"\b(?:ERROR|FATAL|PANIC):",log):raise RuntimeError(log[-4000:])
        return log
    ddl=[]
    for t in m.sorted_tables:
        ddl.append(" ".join(str(CreateTable(t).compile(dialect=postgresql.dialect())).split())+";")
        ddl.extend(" ".join(str(CreateIndex(i).compile(dialect=postgresql.dialect())).split())+";" for i in t.indexes)
    run(ddl+["INSERT INTO commerce_users(email,name,password_hash,role) VALUES ('test@example.test','test','not-real-hash','customer');","INSERT INTO commerce_categories(name) VALUES ('Test');","INSERT INTO commerce_products(category_id,name,description,image,price_cents,stock) VALUES (1,'Fixture','Test product','/assets/headphones.webp',25000,2);","BEGIN;","SELECT id FROM commerce_users WHERE id=1 FOR UPDATE;","SELECT id FROM commerce_products WHERE id=1 FOR UPDATE;","UPDATE commerce_products SET stock=stock-1 WHERE id=1;","INSERT INTO commerce_orders(user_id,idempotency_key,total_cents,shipping_snapshot,payment) VALUES (1,'test-unique',25000,'{}','demo_cod');","INSERT INTO commerce_items(order_id,product_id,name,unit_cents,quantity) VALUES (1,1,'Fixture',25000,1);","INSERT INTO commerce_events(order_id,status) VALUES (1,'placed');","INSERT INTO commerce_movements(product_id,actor_id,delta,reason) VALUES (1,1,-1,'order 1');","COMMIT;"])
    log=run(["DO $$ BEGIN IF (SELECT stock FROM commerce_products WHERE id=1)<>1 OR (SELECT sum(total_cents) FROM commerce_orders)<>25000 OR (SELECT SUM(unit_cents*quantity) FROM commerce_items)<>25000 THEN RAISE EXCEPTION 'bad result'; END IF; END $$;","BEGIN;","UPDATE commerce_products SET stock=stock+1 WHERE id=1;","ROLLBACK;","DO $$ BEGIN IF (SELECT stock FROM commerce_products WHERE id=1)<>1 THEN RAISE EXCEPTION 'rollback failed'; END IF; END $$;","SELECT 'PASS_COMMERCE' AS marker;"])
    assert "PASS_COMMERCE" in log
    print(json.dumps({"status":"PASS","server":version,"tables":len(m.tables),"checks":["DDL","foreign keys defined","transaction","FOR UPDATE syntax","stock decrement","order/item totals","fresh process persistence","rollback"],"limitations":"Single-user mode; no API connection, concurrent requests or managed database durability tested."},indent=2))
