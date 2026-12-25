import unittest
import pandas as pd
from src.cleaning import remove_duplicates, clean_date
from src.quality.validator import DataQualityValidator, QualityRule
from src.quality.report import build_quality_report

class RegressionTests(unittest.TestCase):
    def test_conflicting_ids(self):
        data = pd.DataFrame({"id_transaccion": [1, 1, 2], "monto": [3, 5, 7]})
        self.assertEqual(remove_duplicates(data)["monto"].tolist(), [3, 7])

    def test_date_formats(self):
        result = clean_date(pd.DataFrame({"fecha": ["2025-02-03", "03/02/2025", "bad"]}))
        self.assertEqual(result.fecha.iloc[0], result.fecha.iloc[1])
        self.assertEqual(result.fecha.iloc[0].month, 2)
        self.assertTrue(pd.isna(result.fecha.iloc[2]))

    def test_invalid_rows_are_union(self):
        data = pd.DataFrame({"a": [0, 1], "b": [1, 0]})
        rules = (QualityRule("a", "a", lambda d: d.a > 0), QualityRule("b", "b", lambda d: d.b > 0))
        report = build_quality_report(DataQualityValidator(rules).validate(data), "test")
        self.assertEqual(report["invalid_records"], 2)
        self.assertEqual(report["dq_pass_rate"], 0)

if __name__ == "__main__":
    unittest.main()
