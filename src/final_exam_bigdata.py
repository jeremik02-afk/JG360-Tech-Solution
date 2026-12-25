import sys

import pandas as pd

from mongo.aggregate_queries import MongoAggregate
from mongo.indexes import MongoIndex
from mongo.load_batches import MongoLoader
from src.analysis import run_analysis_pipeline
from src.cleaning import run_cleaning_pipeline
from src.transformation import run_transformation_pipeline


def main():

    print("=" * 70)
    print("BIENVENIDO A NOVAPAY PANAMÁ")
    print("=" * 70)

    if "--ci" in sys.argv:
        option = "S"
    else:
        option = input("\n¿Desea limpiar el dataset? (S/N): ").strip().upper()

    if option == "S":

        df = pd.read_csv("data/transacciones_novapay.csv")

        # Pipeline cleaning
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

        # Pipeline transformation
        df = run_transformation_pipeline(df)

        # Exportación del archivo limpio
        df.to_csv("output/clean_transactions.csv", index=False, encoding="utf-8")

        print("\nSe exportó el dataset limpio a la carpeta output.")

        # Pipeline analysis
        print("\n")
        print("=" * 70)
        print("ANALYSIS PIPELINE")
        print("=" * 70)

        df = run_analysis_pipeline(df)

    else:
        print("\nProceso cancelado")
        return

    if "--ci" in sys.argv:
        option = "N"
    else:
        option = input("\n¿Desea subir el dataset a MongoDB? (S/N): ").strip().upper()

    if option == "S":

        # Subir csv a MongoDB
        print("\n")
        print("=" * 70)
        print("MONGODB - CARGA")
        print("=" * 70)

        loader = MongoLoader()

        loader.connect()


        loader.load_in_batches(df)

        print("\n--- Validación de carga ---")
        print("Filas en CSV:", len(df))
        print("Documentos en MongoDB:", loader.collection.count_documents({}))

        # Crear índices de MongoDB
        print("\n")
        print("=" * 70)
        print("MONGODB - ÍNDICES")
        print("=" * 70)

        index = MongoIndex()

        index.create_indexes(loader.collection)

        print("\nÍndices creados en la colección:")
        print(loader.collection.index_information())

        # Hacer consultas de MongoDB
        print("\n")
        print("=" * 70)
        print("MONGODB - CONSULTAS")
        print("=" * 70)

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

    else:
        print("\nProceso finalizado")
        return


if __name__ == "__main__":
    main()
