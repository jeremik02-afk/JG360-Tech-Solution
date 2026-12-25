import numpy as np
import pandas as pd

# INSPECCIÓN INICIAL - rama feature/initial-inspection


def initial_inspection(df):

    print("=" * 70)
    print("PASO 1 — INSPECCIÓN INICIAL")
    print("=" * 70)

    print("\nDimensiones del dataset: ")
    print(df.shape)
    print("\nTipos de datos: ")
    print(df.dtypes)
    print("\nvalores nulos x columna:")
    print(df.isnull().sum())
    print("\nporcentaje de valores nulos: ")
    print(df.isnull().sum() / df.shape[0] * 100)
    print("\nvalores duplicados: ")
    print(df.duplicated().sum())

    return df


# ELIMINACIÓN DE DUPLICADOS - rama feature/remove-duplicates


def remove_duplicates(df):

    print("=" * 70)
    print("PASO 2 — ELIMINACIÓN DE DUPLICADOS")
    print("=" * 70)

    original_rows = df.shape[0]

    # Filas completamente duplicadas
    print("\neliminando filas completamente duplicadas...")
    df = df.drop_duplicates()
    print("se eliminaron ", original_rows - df.shape[0], " filas duplicadas")
    # Duplicados en id_transaccion
    print("\nduplicados en id_transaccion: ")
    id_trans_before = df[df.duplicated(subset=["id_transaccion"], keep="first")]
    print(id_trans_before.shape[0])
    print("limpieza de id_transaccion duplicados...")
    df = df.drop_duplicates(subset=["id_transaccion"], keep="first")
    print("IDs duplicados eliminados:", len(id_trans_before))
    return df


# NORMALIZACIÓN DE COLUMNAS DE TEXTO


def clean_text_columns(df):

    df = df.copy()

    print("=" * 70)
    print("PASO 3 — NORMALIZACIÓN DE COLUMNAS DE TEXTO")
    print("=" * 70)

    print("\nvalue_counts de tipo_transaccion antes de la limpieza: ")
    print(df["tipo_transaccion"].value_counts())

    df["tipo_transaccion"] = df["tipo_transaccion"].str.replace(
        "RETIROe", "RETIRO", regex=False
    )
    df["tipo_transaccion"] = df["tipo_transaccion"].str.strip().str.upper()
    df["cliente_id"] = df["cliente_id"].str.strip()

    print("\nvalue_counts de tipo_transaccion despues de la limpieza: ")
    print(df["tipo_transaccion"].value_counts())

    return df


# CONVERSIÓN Y VALIDACIÓN DE MONTO - rama feature/convert-amount-type


def clean_amount(df):

    df = df.copy()

    print("=" * 70)
    print("PASO 4 — CONVERSIÓN Y VALIDACIÓN DE MONTO")
    print("=" * 70)

    df["monto"] = df["monto"].astype(str).str.replace("$", "", regex=False)
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
    monto_failed = df["monto"].isna().sum()

    print("\nvalores negativos encontrados: ")
    print((df["monto"] < 0).sum())

    df.loc[df["monto"] < 0, "monto"] = np.nan

    print("\nValores negativos después de la limpieza: ")
    print((df["monto"] < 0).sum())

    print("\nTipo de dato de monto tras la limpieza:")
    print(df["monto"].dtype)

    print(f"\nValores que fallaron la conversión a numérico: {monto_failed}")

    return df


# CONVERSIÓN Y VALIDACIÓN DE DATE- rama feature/convert-date-type


def clean_date(df):

    df = df.copy()

    print("=" * 70)
    print("PASO 5 — CONVERSIÓN Y VALIDACIÓN DE FECHA")
    print("=" * 70)

    print("\nTipo de fecha antes:", df["fecha"].dtype)
    print("\nEjemplos antes:")
    print(df["fecha"].head(15))

    df["fecha"] = pd.to_datetime(
        df["fecha"], format="%Y-%m-%d", errors="coerce"
    ).fillna(pd.to_datetime(df["fecha"], format="%d/%m/%Y", errors="coerce"))
    print("\nTipo de fecha después de la conversión", df["fecha"].dtype)

    date_failed = df["fecha"].isnull().sum()
    print(f"\nFechas que no se pudieron convertir: {date_failed}")

    print("\nEjemplos después:")
    print(df["fecha"].head(15))

    return df


# TRATAMIENTO DE VALORES NULOS


def handle_nulls(df):

    df = df.copy()

    print("=" * 70)
    print("PASO 6 — TRATAMIENTO DE VALORES NULOS")
    print("=" * 70)

    print(f"\nDataset antes de tratamiento de nulos: {df.shape}")

    # Valores antes
    null_amount = df["monto"].isnull().sum()
    null_commission = df["comision"].isnull().sum()
    null_paymenth_metod = df["metodo_pago"].isnull().sum()

    print(f"\nNulos en columna 'monto' antes: {null_amount}")
    print(f"\nNulos en columna 'comision' antes: {null_commission}")
    print(f"\nNulos en columna 'metodo_pago' antes: {null_paymenth_metod} ")

    # columna monto
    df = df.dropna(subset=["monto"]).reset_index(drop=True)
    null_amount_after = df["monto"].isnull().sum()

    # Limpieza columna comision
    df["comision"] = df["comision"].fillna(
        df.groupby("tipo_transaccion")["comision"].transform("median")
    )

    null_commission_after = df["comision"].isnull().sum()

    # columna metodo_pago
    df["metodo_pago"] = df["metodo_pago"].fillna("NOT_SPECIFIED")
    null_paymenth_metod_after = df["metodo_pago"].isnull().sum()

    # Valores después
    print("-" * 70)
    print(f"\nDataset después de tratamiento de nulos: {df.shape}")
    print(f"\nNulos en columna 'monto' después de dropna: {null_amount_after}")
    print(f"\nNulos en comision después: {null_commission_after}")
    print("Ejemplos:")
    print(df["comision"].head(5))
    print(f"\nNulos en columna 'metodo_pago' después: {null_paymenth_metod_after}")
    print("Ejemplos:")
    print(df["metodo_pago"].head(5))

    return df


# FUNCIÓN COMPUESTA PARA EL PIPELINE - rama fix/final-exam-pipeline-import


def run_cleaning_pipeline(df):
    df = initial_inspection(df)
    df = remove_duplicates(df)
    df = clean_text_columns(df)
    df = clean_amount(df)
    df = clean_date(df)
    df = handle_nulls(df)

    return df
