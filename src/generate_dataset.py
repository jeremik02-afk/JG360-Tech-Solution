import argparse
import os
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd


def generate_dataset(n=1_000_000):
    if n < 1:
        raise ValueError('n must be positive')
    os.makedirs('data', exist_ok=True)

    random.seed(7)
    np.random.seed(7)

    canales = ["APP", "WEB", "AGENTE", "ATM"]

    tipos = [
        "DEPOSITO",
        "RETIRO",
        "TRANSFERENCIA",
        "PAGO_SERVICIO",
        "PRESTAMO",
        " deposito ",
        "RETIROe",
    ]

    provincias = ["Panama", "Chiriqui", "Colon", "Veraguas", "Herrera", "Los Santos"]

    estados = ["COMPLETADA", "PENDIENTE", "RECHAZADA"]

    metodos = [
        "TARJETA",
        "EFECTIVO",
        "TRANSFERENCIA_BANCARIA",
        "BILLETERA_DIGITAL",
        None,
    ]

    cols = [
        "id_transaccion",
        "fecha",
        "cliente_id",
        "tipo_transaccion",
        "canal",
        "monto",
        "comision",
        "provincia",
        "estado",
        "metodo_pago",
    ]

    # Generar y escribir en lotes para no saturar memoria con 1M de filas

    chunk_size = 100_000

    header_escrito = False

    if os.path.exists("data/transacciones_novapay.csv"):
        os.remove("data/transacciones_novapay.csv")

    for inicio in range(1, n + 1, chunk_size):

        filas = []

        for i in range(inicio, min(inicio + chunk_size, n + 1)):

            fecha = (
                datetime(2025, 1, 1) + timedelta(days=random.randint(0, 89))
            ).strftime("%Y-%m-%d" if random.random() > 0.25 else "%d/%m/%Y")

            monto = round(random.uniform(5, 3000), 2)

            if random.random() < 0.10:
                monto = f"${monto}"

            if random.random() < 0.06:
                monto = -abs(float(str(monto).replace("$", "")))

            comision = (
                round(random.uniform(0, 15), 2) if random.random() > 0.15 else None
            )

            filas.append(
                [
                    i,
                    fecha,
                    f"CLI{random.randint(1000, 50000)}",
                    random.choice(tipos),
                    random.choice(canales),
                    monto,
                    comision,
                    random.choice(provincias),
                    random.choice(estados),
                    random.choice(metodos),
                ]
            )

        chunk_df = pd.DataFrame(filas, columns=cols)

        if random.random() < 0.3:

            chunk_df = pd.concat(
                [chunk_df, chunk_df.sample(frac=0.02)], ignore_index=True
            )

        chunk_df.to_csv(
            "data/transacciones_novapay.csv",
            mode="a",
            index=False,
            header=not header_escrito,
        )

        header_escrito = True

        print(f"Lote escrito hasta registro {min(inicio+chunk_size, n+1)-1}")

    print(f"Dataset listo: {n:,} registros base en transacciones_novapay.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--rows', type=int, default=1_000_000)
    generate_dataset(parser.parse_args().rows)
