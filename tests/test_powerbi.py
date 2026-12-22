"""Static tests only; DAX and M engine tests are in the Desktop query package."""
from pathlib import Path
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"powerbi"))
from model_spec import TABLES,RELATIONSHIPS,MEASURES
class PowerBIModelTests(unittest.TestCase):
    def test_star_edges(self):
        self.assertEqual(len(RELATIONSHIPS),12)
        self.assertEqual(sum(r[4] for r in RELATIONSHIPS),10)
        for a,b,c,d,_ in RELATIONSHIPS:
            self.assertTrue(a.startswith("fact_") and c.startswith("dim_"))
            self.assertEqual(TABLES[a][b],TABLES[c][d])
    def test_fixed_snapshot_disconnected(self):
        self.assertTrue(all(r[0] not in ("rfm_snapshot","cohort_retention") and r[2] not in ("rfm_snapshot","cohort_retention") for r in RELATIONSHIPS))
    def test_unique_explicit_measures(self):
        self.assertEqual(len(MEASURES),len({m["name"] for m in MEASURES}))
        self.assertTrue(all(m["table"] in TABLES and m["formatString"] for m in MEASURES))
    def test_pbir_reference(self):
        project=ROOT/"powerbi/RetailIQ"
        config=json.loads((project/"RetailIQ.Report/definition.pbir").read_text())
        self.assertEqual((project/"RetailIQ.Report"/config["datasetReference"]["byPath"]["path"]).resolve(),(project/"RetailIQ.SemanticModel").resolve())
    def test_query_count(self):
        import csv
        with (ROOT/"powerbi/dax/validation_expected.csv").open(newline="",encoding="utf-8") as f:
            count=sum(1 for _ in csv.DictReader(f))
        self.assertEqual(count,157)
        actual=sum(p.read_text().count('ROW("Check",') for p in (ROOT/"powerbi/RetailIQ/RetailIQ.SemanticModel/DAXQueries").glob("*.dax"))
        self.assertEqual(actual,count)
if __name__=="__main__":unittest.main()
