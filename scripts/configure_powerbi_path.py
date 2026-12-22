"""Point the generated model at local prepared CSVs. Run with Desktop closed."""
import json,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def configure(folder:Path):
    folder=folder.resolve()
    if not (folder/"fact_order.csv").is_file():raise ValueError("Run prepare_powerbi.py first.")
    # M escapes embedded quotes by doubling them; Windows paths cannot contain literal quotes.
    # Escape M's special character-escape introducer as well.
    value=str(folder).replace('#(', '#(#)(').replace('"','""')
    expr=f'"{value}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
    model_path=ROOT/"powerbi/RetailIQ/RetailIQ.SemanticModel/model.bim"
    model=json.loads(model_path.read_text(encoding="utf-8"))
    params=[p for p in model["model"]["expressions"] if p["name"]=="RetailIQDataFolder"]
    if len(params)!=1:raise ValueError("Expected exactly one folder parameter")
    params[0]["expression"]=expr
    model_path.write_text(json.dumps(model,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (ROOT/"powerbi/power_query/RetailIQDataFolder.m").write_text(expr+"\n",encoding="utf-8")
    print("Power BI project now uses:",folder)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--folder",type=Path,default=ROOT/"data/powerbi_import");a=p.parse_args();configure(a.folder)
