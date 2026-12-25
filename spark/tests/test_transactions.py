import os
import tempfile
import unittest
from pathlib import Path
from pyspark.sql import SparkSession
from spark.jobs.transactions import REQUIRED, run

class SparkETLTests(unittest.TestCase):
    def test_snapshot_and_quarantine(self):
        os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
        spark = SparkSession.builder.master("local[2]").appName("test").config("spark.ui.enabled","false").config("spark.sql.shuffle.partitions","2").getOrCreate()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source = root / "source.csv"
                source.write_text(",".join(REQUIRED)+"\n"
                    "1,2025-01-02,CLI1, retiro ,APP,$500,2,Panama,COMPLETADA,TARJETA\n"
                    "2,03/01/2025,CLI2,DEPOSITO,WEB,20,,Colon,PENDIENTE,\n"
                    "3,invalid,CLI3,RETIRO,APP,20,1,Panama,COMPLETADA,TARJETA\n"
                    "4,2025-01-02,CLI4,RETIRO,APP,12,1,Panama,COMPLETADA,TARJETA\n"
                    "4,2025-01-02,CLI4,RETIRO,APP,13,1,Panama,COMPLETADA,TARJETA\n")
                result = run(spark, str(source), str(root/"lake"))
                self.assertEqual(result, {"raw":5,"silver":2,"quarantine":3})
                rows = spark.read.parquet(str(root/"lake/silver/transactions")).collect()
                self.assertEqual({r.transaction_id for r in rows}, {1,2})
                self.assertTrue(next(r for r in rows if r.transaction_id==1).is_high_value_transaction)
                self.assertEqual(spark.read.parquet(str(root/"lake/gold/channel_summary")).count(),2)
                self.assertEqual(run(spark,str(source),str(root/"lake")),result)
        finally:
            spark.stop()

if __name__ == "__main__":
    unittest.main()
