"""Run only against the disposable MongoDB service in CI."""
import unittest
import pandas as pd
from mongo.load_batches import MongoLoader
from mongo.aggregate_queries import MongoAggregate

class MongoIntegrationTests(unittest.TestCase):
    def test_idempotent_load(self):
        loader = MongoLoader()
        loader.connect()
        try:
            frame = pd.DataFrame({"transaction_id": [1,2], "date": ["2025-01-01","2025-01-02"],
                "amount": [500.0, 20.0], "status": ["COMPLETED","PENDING"],
                "province": ["Panama","Colon"], "client_id": ["a","b"], "transaction_type": ["RETIRO","DEPOSITO"]})
            loader.load_in_batches(frame, 1)
            loader.load_in_batches(frame, 1)
            self.assertEqual(loader.collection.count_documents({"transaction_id":{"$in":[1,2]}}),2)
            self.assertEqual(len(MongoAggregate().find_high_value_transactions(loader.collection)),1)
        finally:
            loader.client.close()
if __name__ == "__main__":
    unittest.main()
