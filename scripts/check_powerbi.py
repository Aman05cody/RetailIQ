"""Validate native text artifact structure and data compatibility (not DAX/M runtime)."""
import argparse,csv,json,re,sys,urllib.request
from pathlib import Path
from urllib.parse import urlparse
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"powerbi"))
from model_spec import TABLES,RELATIONSHIPS,MEASURES
P=ROOT/"powerbi/RetailIQ"; SM=P/"RetailIQ.SemanticModel"
DATA=ROOT/"data/powerbi_import"

def verify(online=False):
    model=json.loads((SM/"model.bim").read_text())["model"]
    tables={t["name"]:t for t in model["tables"]}
    assert set(tables)==set(TABLES)
    counts={}; checked_columns=0
    for name,cols in TABLES.items():
        t=tables[name]
        assert [c["name"] for c in t["columns"]]==list(cols)
        assert [c["sourceColumn"] for c in t["columns"]]==list(cols)
        m=(ROOT/"powerbi/power_query"/(name+".m")).read_text().rstrip()
        assert t["partitions"][0]["source"]["expression"]==m.splitlines()
        f=DATA/(name+".csv")
        data=pd.read_csv(f,dtype=str,keep_default_na=False)
        assert list(data.columns)==list(cols),f"Header mismatch {name}"
        counts[name]=len(data)
        for col,typ in cols.items():
            x=data[col]; x=x[x.ne("")]
            if typ=="int":assert x.str.fullmatch(r"-?\d+").all(),(name,col,"noninteger")
            elif typ=="decimal":
                n=pd.to_numeric(x,errors="coerce");assert np.isfinite(n).all(),(name,col,"invalid numeric")
            elif typ=="bool":assert x.str.lower().isin(["true","false"]).all(),(name,col,"invalid logical")
            elif typ in ("date","datetime"):
                parsed=pd.to_datetime(x,errors="coerce",format="mixed")
                assert parsed.notna().all(),(name,col,"invalid datetime")
                if typ=="date":assert (parsed==parsed.dt.normalize()).all(),(name,col,"invalid date")
            checked_columns+=1
    # Actual model wiring and source data cardinality match.
    actual={(r["fromTable"],r["fromColumn"],r["toTable"],r["toColumn"],r["isActive"]) for r in model["relationships"]}
    assert actual==set(RELATIONSHIPS)
    for r in model["relationships"]:
        assert r["fromCardinality"]=="many" and r["toCardinality"]=="one" and r["crossFilteringBehavior"]=="oneDirection"
    measure_defs={m["name"]:(t["name"],m) for t in model["tables"] for m in t.get("measures",[])}
    assert len(measure_defs)==len(MEASURES) and len(MEASURES)==len({m["name"] for m in MEASURES})
    refs=0
    for m in MEASURES:
        home,definition=measure_defs[m["name"]]
        assert home==m["table"] and definition["expression"]==m["expression"]
        expr=m["expression"]
        for t,c in re.findall(r"'([^']+)'\[([^\]]+)\]",expr):
            assert t in TABLES and c in TABLES[t],(m["name"],t,c)
            refs+=1
        for ref in re.findall(r"(?<!')\[([^\]]+)\]",expr):
            assert ref in measure_defs,(m["name"],ref)
            refs+=1
    date=pd.read_csv(DATA/"dim_date.csv")
    assert date.calendar_date.is_unique and pd.to_datetime(date.calendar_date).diff().dropna().dt.days.eq(1).all()
    assert date.loc[date.is_comparable_month,"month_start"].nunique()==20
    assert next(c for c in tables["dim_date"]["columns"] if c["name"]=="calendar_date")["isKey"]
    pbip=json.loads((P/"RetailIQ.pbip").read_text())
    report=P/pbip["artifacts"][0]["report"]["path"]
    ref=json.loads((report/"definition.pbir").read_text())["datasetReference"]["byPath"]["path"]
    assert (report/ref).resolve()==SM.resolve()
    page_meta=json.loads((report/"definition/pages/pages.json").read_text())
    for page in page_meta["pageOrder"]:
        assert json.loads((report/"definition/pages"/page/"page.json").read_text())["name"]==page
    tests=pd.read_csv(ROOT/"powerbi/dax/validation_expected.csv")
    cases=sum(x.read_text().count('ROW("Check",') for x in (SM/"DAXQueries").glob("Validate_*.dax"))
    assert cases==len(tests)
    # Verify actual PBIR envelope against Microsoft schemas where accessible.
    schema_status={}
    if online:
        import jsonschema
        from referencing import Registry,Resource
        cache={}
        def retrieve(uri):
            if urlparse(uri).hostname!="developer.microsoft.com":raise ValueError("Unexpected schema host "+uri)
            if uri not in cache:
                with urllib.request.urlopen(uri,timeout=15) as r: cache[uri]=json.load(r)
            return Resource.from_contents(cache[uri])
        registry=Registry(retrieve=retrieve)
        for path in [P/"RetailIQ.pbip",SM/"definition.pbism",report/"definition.pbir",*sorted((report/"definition").rglob("*.json"))]:
            obj=json.loads(path.read_text()); url=obj["$schema"]
            try:
                schema=retrieve(url).contents
                cls=jsonschema.validators.validator_for(schema)
                cls(schema,registry=registry).validate(obj)
                schema_status[str(path.relative_to(P))]="PASS"
            except jsonschema.ValidationError as exc:raise AssertionError(f"{path}: {exc.message}") from exc
            except Exception as exc:schema_status[str(path.relative_to(P))]="UNAVAILABLE: "+type(exc).__name__
    result={"status":"PASS","tables":counts,"total_import_rows":sum(counts.values()),"columns_type_checked":checked_columns,
            "relationships":len(actual),"active_relationships":sum(r[-1] for r in actual),"inactive_relationships":sum(not r[-1] for r in actual),
            "measures":len(measure_defs),"measure_reference_checks":refs,"desktop_validation_cases_prepared":cases,
            "pbip_pbir_schema_validation":schema_status,
            "limitations":"Static syntax/structure/type and source references only. No M evaluation, semantic engine DAX evaluation, Desktop open/refresh or theme import tested."}
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--online-schema",action="store_true");a=p.parse_args()
    result=verify(a.online_schema)
    out=ROOT/"reports/generated/powerbi/static_validation.json"
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
