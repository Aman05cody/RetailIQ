"""Optional Linux verification using pgserver==0.1.4 (real bundled PostgreSQL).
Not required for Windows: load_postgres.py targets a standard external PostgreSQL server.
"""
from pathlib import Path
import json
import tempfile
import psycopg
import pgserver
from load_postgres import load,ROOT

def main():
    expected=json.loads((ROOT/"reports/generated/data_quality.json").read_text())
    with tempfile.TemporaryDirectory(prefix="retailiq-pg-") as d:
        server=pgserver.get_server(Path(d)/"db",cleanup_mode="stop")
        try:
            with psycopg.connect(server.get_uri(),autocommit=True) as conn:
                report=load(conn,ROOT/"data/processed",expected)
                # Test safe refusal on existing warehouse and explicit idempotent replacement.
                try:
                    load(conn,ROOT/"data/processed",expected)
                except ValueError as exc:
                    assert "already exists" in str(exc)
                else: raise AssertionError("Existing schema was not protected")
                again=load(conn,ROOT/"data/processed",expected,replace=True)
                assert report["table_counts"]==again["table_counts"]
                assert report["reconciliations"]==again["reconciliations"]
                report["repeat_load"]="PASS - explicit replacement reproduced counts/sums"
                report["existing_schema_guard"]="PASS"
                # Corrupt expected count to fail inside replacement transaction. Previous state must survive.
                bad={**expected,"output_rows":{**expected["output_rows"],"dim_date":-1}}
                try:
                    load(conn,ROOT/"data/processed",bad,replace=True)
                except ValueError as exc:
                    assert "Count mismatch" in str(exc)
                else: raise AssertionError("Failed load did not raise")
                with conn.cursor() as cur:
                    cur.execute("SELECT count(*) FROM retailiq.fact_order")
                    assert cur.fetchone()[0]==report["table_counts"]["fact_order"]
                report["rollback_on_failed_load"]="PASS"
            path=ROOT/"reports/generated/postgres_validation.json"
            path.write_text(json.dumps(report,indent=2)+"\n")
            print(json.dumps(report,indent=2))
        finally:
            server.cleanup()
if __name__=="__main__": main()
