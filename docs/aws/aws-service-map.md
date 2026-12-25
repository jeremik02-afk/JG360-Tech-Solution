# AWS service map — NovaPay / JG360-Tech-Solution

## Architecture at a glance

```mermaid
flowchart LR
    A[Python generator / synthetic CSV] --> B[S3 Bronze]
    B --> C[AWS Glue 5.0 / PySpark]
    C --> D[S3 Silver / Parquet]
    C --> Q[S3 Quarantine]
    D --> G[S3 Gold / channel summary]
    G --> K[Glue Data Catalog]
    G --> T[Amazon Athena]
    K --> T
    T --> R[S3 query results]
    C --> L[CloudWatch logs]
    T --> L
    I[IAM execution role] -. authorized access .-> C
    H[Terraform] -. provisions .-> B
    H -. provisions .-> C
    H -. provisions .-> K
    H -. provisions .-> T
```

## What each service contributes

| Service | Role in the architecture | Repository implementation |
|---|---|---|
| Amazon S3 | Object storage for raw, curated and analytics datasets | terraform/modules/s3 |
| AWS Glue 5.0 | Managed Spark batch processing | terraform/modules/glue and spark/jobs/transactions.py |
| Glue Data Catalog | External Parquet table metadata for Gold | terraform/modules/glue |
| Amazon Athena | Serverless SQL over the Gold data | terraform/modules/athena and aws/athena/queries |
| AWS IAM | Service execution identity and scoped permissions | terraform/modules/iam |
| Amazon CloudWatch | Glue execution logs and Athena workgroup metrics | Job logging and workgroup metric configuration |
| Terraform | Infrastructure as code, separate dev/prod templates | terraform/environments |
| GitHub Actions | Verify Pandas, Spark, MongoDB and Terraform code | .github/workflows |
| Power BI | Existing local BI artifact | powerbi (not a live Athena connection) |

The local MongoDB and Pandas components remain available as an independent academic demonstration. SageMaker, Bedrock, orchestration and production BI refresh are not required for the cloud MVP and are not deployed.

## Technology choices

Glue 5.0 uses Spark 3.5.4, Python 3.11 and Java 17. The Spark job uses those versions in CI. Parquet preserves typed, columnar data; Silver partitions by year/month/day; Gold aggregates by channel/status to reduce query scans. Athena reads the Gold table directly from S3; the catalog is metadata, not a duplicate copy of the data.

Official runtime reference: https://docs.aws.amazon.com/glue/latest/dg/release-notes.html

Operating procedure: [cloud runbook](../operations/cloud-runbook.md).
