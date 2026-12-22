"""Synthetic verification tests for the independent analytics comparator."""
from pathlib import Path
import sys
import tempfile
import unittest
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_analytics import ratio,validate

class AnalyticsTests(unittest.TestCase):
    def test_zero_denominator_blank(self):
        self.assertTrue(np.isnan(ratio(5,0)))
        y=ratio(pd.Series([1.,4.]),pd.Series([0.,2.]))
        self.assertTrue(pd.isna(y.iloc[0]))
        self.assertEqual(y.iloc[1],2.)
    def test_comparator_detects_exact_count_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            pd.DataFrame({"placed_orders":[10],"repeat_rate":[0.5]}).to_csv(p/"v_executive.csv",index=False)
            r=validate({"v_executive":pd.DataFrame({"placed_orders":[11],"repeat_rate":[0.5]})},p)
            self.assertEqual(r["v_executive"]["status"],"FAIL")
            self.assertEqual(r["v_executive"]["mismatches"][0]["column"],"placed_orders")
    def test_comparator_distinguishes_null_and_zero(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            pd.DataFrame({"first_month":["2017-01-01"],"offset_month":[1],"active_customers":[0],"retention_rate":[0.]}).to_csv(p/"v_cohort_retention.csv",index=False)
            expected=pd.DataFrame({"first_month":["2017-01-01"],"offset_month":[1],"active_customers":[np.nan],"retention_rate":[np.nan]})
            r=validate({"v_cohort_retention":expected},p)
            self.assertEqual(r["v_cohort_retention"]["status"],"FAIL")
    def test_comparator_checks_keys_and_order(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            data=pd.DataFrame({"order_status":["a","b"],"orders":[10,20],"order_share":[1/3,2/3]})
            data.iloc[::-1].to_csv(p/"v_order_status.csv",index=False)
            self.assertEqual(validate({"v_order_status":data},p)["v_order_status"]["status"],"PASS")

if __name__=="__main__":unittest.main()
