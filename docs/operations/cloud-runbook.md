# NovaPay Cloud MVP

The original Pandas pipeline remains supported. The distributed variant provides a reproducible full-snapshot ETL: CSV Bronze -> Spark Silver (partitioned Parquet), rejected records in Quarantine, aggregated Gold. Conflicting duplicate IDs are all quarantined in this variant rather than arbitrarily selecting a winner. No banking or customer production data is included.

## Local distributed run

```sh
python -m pip install pyspark==3.5.4
python -m src.generate_dataset --rows 10000
spark-submit spark/jobs/transactions.py --input data/transacciones_novapay.csv --output output/lake
python -m unittest discover -s spark/tests -v
```

Requires Java 17 and Python 3.11 (AWS Glue 5.0 compatibility). Source: https://docs.aws.amazon.com/glue/latest/dg/release-notes.html.

## Infrastructure

Terraform dev and prod templates provision a dedicated S3 bucket (blocked public access, versioning, encryption), execution role scoped to the bucket and Glue logs, Glue ETL job and Gold catalog table, and Athena workgroup with a per-query scan cutoff. CI initializes and validates both templates; it does not deploy or use AWS credentials.

For a future authorized deployment, configure an AWS identity with appropriate permissions and a unique S3 bucket name, review the Terraform plan and expected service charges before applying. Do not apply in an existing/shared bucket or production account. This project deliberately does not auto-deploy or create schedules. The Spark job overwrites only the dedicated demo output prefixes, and is limited to a single concurrent Glue run.

In AWS, stage the generated synthetic CSV in the Bronze prefix, run the Glue job once manually, review CloudWatch logs and quarantine, and execute aws/athena/queries/channel_summary.sql using the generated workgroup and catalog database. S3 versioning retains older objects; storage, Glue compute and Athena queries may incur costs. No credentials should be committed. For shared infrastructure, add a remote state backend, access reviews, retention policy and monitoring alarms before use.

## Scope

Cloud implementation for a portfolio MVP; live deployment, account-specific permissions, Power BI service refresh, machine learning and production operational readiness are outside the verified local release.
