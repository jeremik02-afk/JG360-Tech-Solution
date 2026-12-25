"""Batch Bronze -> Silver/Quarantine -> Gold, compatible with AWS Glue 5.0."""
import argparse
from pyspark.sql import SparkSession, functions as F, Window

REQUIRED = ("id_transaccion","fecha","cliente_id","tipo_transaccion","canal",
            "monto","comision","provincia","estado","metodo_pago")

def transform(raw):
    """Keep the original columns in quarantine; reject ambiguous duplicate IDs."""
    if set(REQUIRED) - set(raw.columns):
        raise ValueError("Missing mandatory source columns")
    clean = (raw.withColumn("transaction_id", F.expr("try_cast(id_transaccion as bigint)"))
        .withColumn("date", F.coalesce(F.try_to_timestamp("fecha", F.lit("yyyy-MM-dd")),
                                       F.try_to_timestamp("fecha", F.lit("dd/MM/yyyy"))))
        .withColumn("client_id", F.trim("cliente_id"))
        .withColumn("transaction_type", F.regexp_replace(F.upper(F.trim("tipo_transaccion")), "^RETIROE$", "RETIRO"))
        .withColumn("channel", F.upper(F.trim("canal")))
        .withColumn("amount", F.expr("try_cast(regexp_replace(monto, '[$]', '') as double)"))
        .withColumn("commission", F.expr("try_cast(comision as double)"))
        .withColumn("province", F.trim("provincia"))
        .withColumn("status", F.when(F.col("estado") == "COMPLETADA", "COMPLETED")
                              .when(F.col("estado") == "PENDIENTE", "PENDING")
                              .when(F.col("estado") == "RECHAZADA", "REJECTED"))
        .withColumn("payment_method", F.coalesce(F.upper(F.trim("metodo_pago")), F.lit("NOT_SPECIFIED")))
        .withColumn("id_count", F.count("*").over(Window.partitionBy("transaction_id"))))
    def missing(col): return F.col(col).isNull()
    def invalid_domain(col, values): return missing(col) | ~F.col(col).isin(*values)
    def invalid_number(col): return missing(col) | F.isnan(col) | (F.abs(F.col(col)) == float("inf")) | (F.col(col) < 0)
    reason = (F.when(missing("transaction_id") | (F.col("transaction_id") <= 0), "invalid_id")
        .when(F.col("id_count") > 1, "duplicate_id")
        .when(missing("date"), "invalid_date")
        .when(missing("client_id") | (F.col("client_id") == ""), "invalid_client")
        .when(invalid_domain("transaction_type", ["DEPOSITO","RETIRO","TRANSFERENCIA","PAGO_SERVICIO","PRESTAMO"]), "invalid_type")
        .when(invalid_domain("channel", ["APP","WEB","AGENTE","ATM"]), "invalid_channel")
        .when(invalid_number("amount"), "invalid_amount")
        .when(F.col("comision").isNotNull() & invalid_number("commission"), "invalid_commission")
        .when(invalid_domain("province", ["Panama","Chiriqui","Colon","Veraguas","Herrera","Los Santos"]), "invalid_province")
        .when(missing("status"), "invalid_status")
        .when(invalid_domain("payment_method", ["TARJETA","EFECTIVO","TRANSFERENCIA_BANCARIA","BILLETERA_DIGITAL","NOT_SPECIFIED"]), "invalid_payment"))
    checked = clean.withColumn("reject_reason", reason)
    quarantine = checked.filter(F.col("reject_reason").isNotNull()).select(*REQUIRED, "reject_reason")
    silver = (checked.filter(F.col("reject_reason").isNull())
        .withColumn("quarter", F.concat(F.lit("Q"), F.quarter("date"), F.lit("-"), F.year("date")))
        .withColumn("amount_range", F.when(F.col("amount") < 50, "LOW").when(F.col("amount") < 500, "MEDIUM").otherwise("HIGH"))
        .withColumn("commission_percentage", F.when((F.col("amount") == 0) | F.col("commission").isNull(), F.lit(0.0)).otherwise(F.round(F.col("commission") / F.col("amount") * 100, 2)))
        .withColumn("is_high_value_transaction", (F.col("amount") >= 500) & (F.col("status") == "COMPLETED"))
        .withColumn("year", F.year("date")).withColumn("month", F.month("date")).withColumn("day", F.dayofmonth("date"))
        .select("transaction_id","date","client_id","transaction_type","channel","amount","commission",
                "province","status","payment_method","quarter","amount_range","commission_percentage","is_high_value_transaction","year","month","day"))
    return silver, quarantine

def aggregate(silver):
    return silver.groupBy("channel","status").agg(F.count("*").alias("transactions"),
        F.round(F.sum("amount"), 2).alias("total_amount"))

def run(spark, input_path, output_root):
    raw = spark.read.option("header", True).csv(input_path)
    silver, quarantine = transform(raw)
    # Full snapshot replacement: use a dedicated demo prefix, never a shared dataset.
    silver.write.mode("overwrite").partitionBy("year","month","day").parquet(output_root+"/silver/transactions")
    quarantine.write.mode("overwrite").parquet(output_root+"/quarantine/transactions")
    aggregate(silver).write.mode("overwrite").parquet(output_root+"/gold/channel_summary")
    return {"raw": raw.count(), "silver": silver.count(), "quarantine": quarantine.count()}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args, _ = parser.parse_known_args()  # Glue supplies extra arguments.
    spark = SparkSession.builder.appName("NovaPay ETL").getOrCreate()
    try:
        print(run(spark, args.input, args.output))
    finally:
        spark.stop()
