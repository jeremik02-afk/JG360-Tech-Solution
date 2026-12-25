import os
import time

from dotenv import load_dotenv
from pymongo import MongoClient, ReplaceOne
import pandas as pd

load_dotenv()


class MongoLoader:

    def connect(self, uri=None):

        uri = uri or os.environ.get("MONGO_URI", "mongodb://localhost:27017/")

        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)

        self.client.admin.command("ping")

        self.collection = self.client["novapay_db"]["transactions"]

        print("Conexión establecida correctamente.")

    def load_in_batches(self, df, batch_size=25000):

        if batch_size <= 0:
            raise ValueError('batch_size must be positive')
        if df.transaction_id.isna().any() or not df.transaction_id.is_unique:
            raise ValueError('Transaction IDs must be non-null and unique')
        self.collection.create_index('transaction_id', unique=True)
        total = len(df)

        batch_times = []

        for start in range(0, total, batch_size):

            batch = df.iloc[start : start + batch_size]

            batch = batch.copy()
            batch["date"] = pd.to_datetime(batch["date"], errors="raise")
            docs = batch.astype(object).where(pd.notna(batch), None).to_dict(orient="records")

            batch_start = time.time()

            self.collection.bulk_write([ReplaceOne({"transaction_id": doc["transaction_id"]}, doc, upsert=True) for doc in docs], ordered=False)

            batch_times.append(time.time() - batch_start)

            print(f"Procesados {start + len(docs)} / {total} documentos")

        return batch_times
