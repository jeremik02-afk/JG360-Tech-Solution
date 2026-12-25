terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}
variable "region" {
  type    = string
  default = "us-east-1"
}
variable "bucket_name" {
  type = string
}
provider "aws" {
  region = var.region
}
locals {
  name = "jg360-prod"
}
module "storage" {
  source      = "../../modules/s3"
  bucket_name = var.bucket_name
}
module "iam" {
  source     = "../../modules/iam"
  name       = local.name
  bucket_arn = module.storage.arn
}
module "glue" {
  source      = "../../modules/glue"
  name        = local.name
  bucket_name = module.storage.name
  role_arn    = module.iam.role_arn
  script_path = "${path.module}/../../../spark/jobs/transactions.py"
}
module "athena" {
  source      = "../../modules/athena"
  name        = local.name
  bucket_name = module.storage.name
}
output "bucket" { value = module.storage.name }
output "glue_job" { value = module.glue.job_name }
output "catalog_database" { value = module.glue.database }
output "athena_workgroup" { value = module.athena.workgroup }
