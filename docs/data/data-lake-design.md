# Data lake design — implemented cloud MVP

## Layer contract

| Layer | Location in dedicated bucket | Format | Purpose |
|---|---|---|---|
| Bronze | bronze/transactions/ | CSV | Input accepted as supplied |
| Silver | demo/silver/transactions/year=YYYY/month=M/day=D/ | Parquet | Typed valid transactions; one row per transaction ID |
| Quarantine | demo/quarantine/transactions/ | Parquet | Original rejected records and first reject reason |
| Gold | demo/gold/channel_summary/ | Parquet | Count and total amount by channel and status |
| Query results | athena-results/ | Athena result files | Isolated query output |
| Job script | scripts/transactions.py | Python | Versioned via Git and Terraform |
| Glue temporary | demo/tmp/ | Managed temporary objects | Temporary job operations |

## ETL

Bronze CSV contains original Spanish field names and mixed dates. Spark renames fields, normalizes transaction and payment categories, validates positive IDs, accepted domains, dates and numeric values, and produces derived attributes. Unparseable amounts, invalid dates, non-finite numbers and duplicate IDs are quarantined. All rows with a repeated ID are rejected to avoid selecting a nondeterministic winner. A missing commission remains null; the commission percentage is zero if commission is unknown or amount is zero, a demonstration convention, not a measured zero commission. Quarantine preserves original columns and first rejection code for diagnosis.

Silver output uses the schema described in [data contract](data-contract.md), with partition columns year, month, day. Gold is grouped by channel and status, containing transaction count (bigint) and sum of amount (double). Athena external table is registered by Terraform for Gold only. Silver and Quarantine remain queryable via Spark.

## Idempotency and limitations

The same complete source dataset produces the same logical snapshot, not duplicate appended rows. Each Spark run overwrites only the dedicated demo Silver, Quarantine and Gold prefixes. These three writes are not one atomic multi-table transaction. Do not use the snapshot writer for live concurrent workloads or shared data. In a production design, consider transactional tables, execution manifests, isolated staging and atomic promotion.

Bronze is not rewritten by the ETL. The bucket is versioned; the role can read Bronze but cannot delete or overwrite it. Input upload is a distinct operator action. The MVP does not enforce object lock or formal immutable retention. No PII or real bank transactions are included.

## Quality evidence

The integration test creates a fixture with valid data, a bad date and conflicting duplicate IDs; it verifies 5 raw = 2 Silver + 3 Quarantine, expected Gold groups, the high-value boundary and replay consistency. The existing Pandas pipeline separately validates six tests and generated synthetic data.

The architecture is infrastructure code plus a CI-verified local Spark pipeline; AWS deployment and real service-to-service traffic are not demonstrated.
