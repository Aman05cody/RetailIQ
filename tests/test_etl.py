"""Focused synthetic fixtures, deliberately separate from actual source data."""
import sys
import unittest
from pathlib import Path
from decimal import Decimal
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from run_etl import cents,date_key
from load_postgres import TABLES

class ETLTests(unittest.TestCase):
    def test_exact_cents(self):
        self.assertEqual(cents(pd.Series([0,0.01,10.23,4.99])).tolist(),[0,1,1023,499])
    def test_fractional_cent_rejected(self):
        for value in [0.001,-1,None,float("inf")]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError): cents(pd.Series([value]))
    def test_date_key_nullable(self):
        result=date_key(pd.Series(pd.to_datetime(["2018-01-09",None])))
        self.assertEqual(result.iloc[0],20180109)
        self.assertTrue(pd.isna(result.iloc[1]))
    def test_grain_aggregation(self):
        items=pd.DataFrame({"order_id":["a","a"],"price":[100,200]})
        payments=pd.DataFrame({"order_id":["a","a","a"],"value":[100,100,100]})
        # Example of failure and intended prevention.
        wrong=items.merge(payments,on="order_id")
        self.assertEqual(wrong.price.sum(),900)
        correct=items.groupby("order_id").price.sum().to_frame().join(payments.groupby("order_id").value.sum())
        self.assertEqual(correct.loc["a","price"],300)
        self.assertEqual(correct.loc["a","value"],300)
