# Security and scope

| Control | Implemented | Not implemented |
|---|---|---|
| S3 access | Public-access block, encryption, versioning | Object lock, customer-managed KMS key, access logging |
| Glue identity | Trust only glue.amazonaws.com, prefix-specific read/write/delete permissions | Organization-specific guardrails, Lake Formation policies |
| Query cost | Athena workgroup cutoff and metrics | Monthly budget, automatic shutdown |
| Credentials | No credentials in repository or CI; local Terraform state ignored | Configured AWS authentication or deployment |
| Workload isolation | Dedicated demo prefix, one concurrent job | Transactional promotion, production workload isolation |
| Logs | Glue and Athena metrics | Alarms, centralized log retention and incident workflows |

Do not deploy these demonstration templates into a production account without an authorized security and cost review. Synthetic transactions are for education only.
