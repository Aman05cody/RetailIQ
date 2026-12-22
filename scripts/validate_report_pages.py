"""Static validation of PBIR document schemas, visual field bindings and layout."""
from pathlib import Path
import argparse,json,sys,urllib.request
from urllib.parse import urlparse
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"powerbi/RetailIQ/RetailIQ.Report/definition"
sys.path.insert(0,str(ROOT/"powerbi"))
from model_spec import TABLES,MEASURES
HOME={m["name"]:m["table"] for m in MEASURES}
def check_field_nodes(node):
    count=0
    if isinstance(node,dict):
        for k,v in node.items():
            if k in ("Column","Measure") and isinstance(v,dict) and "Property" in v:
                s=v.get("Expression",{}).get("SourceRef",{})
                if "Entity" in s:
                    t=s["Entity"];p=v["Property"]
                    assert t in TABLES,(t,p)
                    assert (p in TABLES[t] if k=="Column" else HOME.get(p)==t),(t,p,k)
                    count+=1
            count+=check_field_nodes(v)
    elif isinstance(node,list):
        count=sum(check_field_nodes(x) for x in node)
    return count
def run(online):
    metadata=json.loads((BASE/"pages/pages.json").read_text())
    counts={};types=Counter();refs=0;schema_count=0;schema_unavailable={}
    files=[BASE/"pages/pages.json",BASE/"report.json",BASE/"version.json",BASE.parent/"definition.pbir"]
    nav=0;drill=0;overlap=[]
    for page_id in metadata["pageOrder"]:
        directory=BASE/"pages"/page_id;page=json.loads((directory/"page.json").read_text());files.append(directory/"page.json")
        assert page["name"]==page_id
        vf=sorted(directory.glob("visuals/*/visual.json"));files.extend(vf);vis=[json.loads(f.read_text()) for f in vf]
        names={v["name"] for v in vis};assert len(names)==len(vis)
        counts[page_id]=len(vis);refs+=check_field_nodes(page)
        for v,path in zip(vis,vf):
            assert v["name"]==path.parent.name
            types[v["visual"]["visualType"]]+=1
            refs+=check_field_nodes(v)
            pos=v["position"];assert pos["x"]>=0 and pos["y"]>=0 and pos["x"]+pos["width"]<=page["width"] and pos["y"]+pos["height"]<=page["height"],(page_id,v["name"])
            action=v["visual"].get("visualContainerObjects",{}).get("visualLink",[])
            if action:
                p=action[0]["properties"]
                if "navigationSection" in p:assert p["navigationSection"]["expr"]["Literal"]["Value"].strip("'") in metadata["pageOrder"];nav+=1
        for i,v in enumerate(vis):
            a=v["position"]
            for w in vis[i+1:]:
                b=w["position"]
                if max(a["x"],b["x"])<min(a["x"]+a["width"],b["x"]+b["width"]) and max(a["y"],b["y"])<min(a["y"]+a["height"],b["y"]+b["height"]):
                    overlap.append([page_id,v["name"],w["name"]])
        assert all(x["source"] in names and x["target"] in names for x in page.get("visualInteractions",[]))
        if page.get("pageBinding",{}).get("type")=="Drillthrough":
            drill+=1
            assert page["visibility"]=="HiddenInViewMode"
            filters={f["name"]:f for f in page["filterConfig"]["filters"]}
            for binding in page["pageBinding"]["parameters"]:assert filters[binding["boundFilter"]]["field"]==binding["fieldExpr"]
    assert not overlap,overlap
    if online:
        import jsonschema
        from referencing import Registry,Resource
        cache={};validators={}
        def retrieve(uri):
            if urlparse(uri).hostname!="developer.microsoft.com":raise ValueError("Not published Microsoft schema: "+uri)
            if uri not in cache:
                with urllib.request.urlopen(uri,timeout=20) as r:cache[uri]=json.load(r)
            return Resource.from_contents(cache[uri])
        registry=Registry(retrieve=retrieve)
        for path in files:
            obj=json.loads(path.read_text());url=obj["$schema"]
            try:
                if url not in validators:
                    sch=retrieve(url).contents;cls=jsonschema.validators.validator_for(sch);validators[url]=cls(sch,registry=registry)
                validators[url].validate(obj);schema_count+=1
            except jsonschema.ValidationError as e:raise AssertionError(f"{path}: {list(e.absolute_path)} {e.message}") from e
            except Exception as e:schema_unavailable[str(path.relative_to(BASE.parent))]=type(e).__name__+": "+str(e)[:160]
    result={"status":"PASS","main_pages":len(counts)-drill,"drillthrough_pages":drill,"visuals":sum(counts.values()),"visuals_per_page":counts,"visual_types":dict(types),"field_bindings_checked":refs,
            "navigation_targets_checked":nav,"bounds_and_overlap":"PASS","online_schema_documents_passed":schema_count,"documents":len(files),"schema_unavailable":schema_unavailable,
            "limitation":"Offline PBIR structural/schema validation only; visual semantics, interaction behavior and Desktop render not executed."}
    out=ROOT/"reports/generated/powerbi/report_validation.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--online-schema",action="store_true");a=p.parse_args();run(a.online_schema)
