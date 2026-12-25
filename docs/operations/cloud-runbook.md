# AWS deployment and verification runbook

**Status:** Portfolio MVP. CI verifies the Python/Spark code, disposable MongoDB and Terraform configuration. No AWS account credentials, resources or real financial data are required for CI. Deployment below is an optional exercise for an authorized account owner, not an action already performed.

## 1. Prerequisites

- Git, Python 3.11 and Java 17 for the local Spark run.
- Terraform 1.9+ and AWS CLI v2 if validating or later planning infrastructure.
- For an actual deployment only: a dedicated AWS sandbox and authorized identity, a region with Glue 5.0 support, a unique bucket name, and approved spending/cleanup policy.

Never put AWS access keys or secrets into source code, Git, `.tfvars`, screenshots or CI logs. This repository does not request AWS credentials. Use an organization-approved role or short-lived authenticated session.

## 2. Validate on your computer without AWS credentials

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ci.txt
python -m pytest -q
python -m src.generate_dataset --rows 10000
python -m src.run_local
python -m pip install pyspark==3.5.4
python -m unittest discover -s spark/tests -v
spark-submit spark/jobs/transactions.py --input data/transacciones_novapay.csv --output output/lake
```

Check Parquet directories under output/lake and logs reporting raw, Silver and quarantine counts. For Terraform schema validation only:

```bash
terraform -chdir=terraform/environments/dev init -backend=false
terraform -chdir=terraform/environments/dev validate
terraform -chdir=terraform/environments/prod init -backend=false
terraform -chdir=terraform/environments/prod validate
```

These commands install provider plugins and validate the configuration, but do not create AWS resources.

## 3. Infrastructure breakdown

| Module | Resources | Key controls |
|---|---|---|
| s3 | Dedicated bucket | Public access blocked, SSE-S3 encryption, versioning |
| iam | Glue service role and inline policy | Read Bronze/scripts; write/delete only demo output; scoped CloudWatch log access |
| glue | Uploaded job script, Glue ETL job, catalog database and Gold table | Glue 5.0, 2 G.1X workers, 15-minute timeout, one concurrent run, no retries, no schedules |
| athena | Workgroup | Enforced results location, encrypted outputs, CloudWatch metrics, 100 MB scan cutoff per query |

The dev and prod directories are independent configurations and must use distinct bucket names. The prod template is a structural example, not production certification. State is local by default and must be kept private; a team deployment requires remote encrypted state, appropriate locking and access controls.

## 4. Optional cloud deployment checklist (not executed)

Before any deployment, an authorized AWS account owner should review IAM permissions, cost estimates, region and naming. The following plan command is illustrative and requires AWS authentication; it does not deploy:

```bash
terraform -chdir=terraform/environments/dev plan -var='bucket_name=YOUR-UNIQUE-SANDBOX-BUCKET'
```

Review all resources in the plan. Deploy only when cost and account ownership are approved. An authorized operator can use the approved plan in Terraform; don't use automatic approval. Do not use a shared or existing bucket. The private execution role is separate from the operator identity.

After an approved deployment, Terraform outputs the bucket, Glue job, catalog database and workgroup. Stage the synthetic input in the Bronze prefix, not Silver:

```bash
aws s3 cp data/transacciones_novapay.csv s3://YOUR-BUCKET/bronze/transactions/transacciones_novapay.csv
aws glue start-job-run --job-name YOUR-GLUE-JOB
```

The second command starts billable processing and is for authorized deployment only. Record its JobRunId; check the status with `aws glue get-job-run --job-name YOUR-GLUE-JOB --run-id YOUR-JOB-RUN-ID`. Do not repeat a failed job without reviewing its logs.

## 5. Data quality and verification

- Inspect the Glue job result and CloudWatch log groups under the Glue console.
- Check that Bronze row count equals Silver plus Quarantine and that the Silver IDs are unique.
- Inspect the rejection reason before deciding on correction/reprocessing.
- In Athena, select the output catalog database and workgroup from Terraform, then execute `aws/athena/queries/channel_summary.sql` in the query editor.
- Compare Gold counts and sums against Silver. A replay with unchanged input should not increase logical totals.
- Preserve generated evidence only when it is synthetic and does not include internal account IDs, tokens or private financial data.

## 6. Cost, security and lifecycle

S3 storage and versions, Glue worker runtime, Athena scanned data and logs can incur charges. A per-query cutoff is not a monthly budget. The job is intentionally unscheduled and has conservative demo limits, not a guarantee of free operation. Review the AWS pricing pages and establish spending notifications before enabling AWS resources. Retention policy, budgets, alerting and automatic cleanup are intentionally not provisioned by this MVP.

The versioned bucket retains historical object versions. Terraform does not force-delete the bucket. An authorized account owner should inspect versioned objects, review retention needs, remove only the dedicated sandbox objects when safe, and review a destruction plan separately. Do not delete shared resources or real data. Check the AWS Billing console after teardown.

## 7. Troubleshooting

| Symptom | Diagnose |
|---|---|
| Glue AccessDenied | Confirm the job role has the correct S3 prefix and CloudWatch permissions; never grant blanket administrator access as a workaround |
| No input files | Check the Bronze object path and region; the job expects CSV with the documented headers |
| High quarantine count | Examine reject_reason; review date format, amount, IDs and allowed categories |
| Athena table empty | Check successful Glue completion and Gold Parquet output path, then select the correct database/workgroup |
| Terraform errors | Re-run init/validate, inspect provider version and plan; don't force apply |
| Unexpected cost | Stop additional runs, inspect Billing and usage, and review sandbox teardown with the account owner |

## References

- AWS Glue runtime: https://docs.aws.amazon.com/glue/latest/dg/release-notes.html
- Athena workgroups: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/athena_workgroup
- [AWS service map](../aws/aws-service-map.md)
- [Data lake design](../data/data-lake-design.md)
