from contextlib import redirect_stdout
from io import StringIO

import pandas as pd
from flask import Flask, render_template, send_file

from mongo.aggregate_queries import MongoAggregate
from mongo.indexes import MongoIndex
from mongo.load_batches import MongoLoader
from src.analysis import run_analysis_pipeline
from src.cleaning import run_cleaning_pipeline
from src.generate_dataset import generate_dataset
from src.transformation import run_transformation_pipeline

app = Flask(__name__)

etl_logs = ""

mongo_logs_cache = ""


@app.route("/")
def home():

    return render_template("index.html", etl_done=False, mongo_done=False)


@app.route("/generate_dataset")
def generate_dataset_route():

    generate_dataset()

    return render_template(
        "index.html",
        dataset_message="✅ Dataset generado correctamente.",
        logs=None,
        etl_done=False,
        mongo_done=False,
        mongo_logs=None,
        query_logs=None,
    )


@app.route("/run_pipeline")
def run_pipeline():

    global etl_logs

    logs = StringIO()

    with redirect_stdout(logs):

        df = pd.read_csv("data/transacciones_novapay.csv")

        print("\n")
        print("=" * 70)
        print("CLEANING PIPELINE")
        print("=" * 70)

        df = run_cleaning_pipeline(df)

        print("\nDataset después de limpieza:")
        print(df.shape)
        print(df.head())

        print("\n")
        print("=" * 70)
        print("TRANSFORMATION PIPELINE")
        print("=" * 70)

        df = run_transformation_pipeline(df)

        df.to_csv(
            "output/clean_transactions.csv",
            index=False,
            encoding="utf-8",
        )

        print("\nSe exportó el dataset limpio a la carpeta output.")

        print("\n")
        print("=" * 70)
        print("ANALYSIS PIPELINE")
        print("=" * 70)

        df = run_analysis_pipeline(df)

        print("\nPipeline de limpieza terminado")
        print("\n--- Dataset final ---")
        print("Filas finales:", df.shape[0])
        print("Columnas finales:", df.shape[1])

    etl_logs = logs.getvalue()

    return render_template(
        "index.html",
        logs=etl_logs,
        etl_done=True,
        mongo_done=False,
        mongo_logs=None,
        query_logs=None,
    )


@app.route("/download_clean_transactions")
def download_clean_transactions():

    return send_file(
        "../output/clean_transactions.csv",
        as_attachment=True,
        download_name="clean_transactions.csv",
        mimetype="text/csv",
    )


@app.route("/download_channel_summary")
def download_channel_summary():

    return send_file(
        "../output/channel_summary.csv",
        as_attachment=True,
        download_name="channel_summary.csv",
        mimetype="text/csv",
    )


@app.route("/run_mongo")
def run_mongo():

    global mongo_logs_cache

    mongo_logs = StringIO()

    with redirect_stdout(mongo_logs):

        df = pd.read_csv("output/clean_transactions.csv")

        print("MONGODB - CARGA")

        loader = MongoLoader()

        loader.connect()


        loader.load_in_batches(df)

        print("\n--- Validación de carga ---")
        print("Filas en CSV:", len(df))
        print("Documentos en MongoDB:", loader.collection.count_documents({}))

        print("\nMONGODB - ÍNDICES")

        index = MongoIndex()

        index.create_indexes(loader.collection)

        print("\nÍndices creados en la colección:")
        print(loader.collection.index_information())

    mongo_logs_cache = mongo_logs.getvalue()

    return render_template(
        "index.html",
        mongo_logs=mongo_logs_cache,
        logs=etl_logs,
        query_logs=None,
        etl_done=True,
        mongo_done=True,
    )


@app.route("/run_mongo_aggregate")
def run_mongo_aggregate():

    query_logs = StringIO()

    with redirect_stdout(query_logs):

        print("MONGODB - CONSULTAS")

        loader = MongoLoader()
        loader.connect()

        aggregate = MongoAggregate()

        print("\n--- Transacciones por provincia ---")

        province_results = aggregate.aggregate_by_province(loader.collection)

        for doc in province_results:
            print(doc)

        print("\n--- Monto por tipo de transacción completada ---")

        type_results = aggregate.aggregate_completed_by_type(loader.collection)

        for doc in type_results:
            print(doc)

        print("\n--- Top 10 transacciones de alto valor ---")

        high_value_results = aggregate.find_high_value_transactions(loader.collection)

        for doc in high_value_results:
            print(doc)

    return render_template(
        "index.html",
        query_logs=query_logs.getvalue(),
        mongo_logs=mongo_logs_cache,
        logs=etl_logs,
        etl_done=True,
        mongo_done=True,
    )


if __name__ == "__main__":

    app.run(host="127.0.0.1", debug=False)
