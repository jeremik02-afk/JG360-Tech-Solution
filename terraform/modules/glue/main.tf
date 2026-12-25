variable "name" { type = string }
variable "bucket_name" { type = string }
variable "role_arn" { type = string }
variable "script_path" { type = string }

resource "aws_s3_object" "job" {
  bucket = var.bucket_name
  key    = "scripts/transactions.py"
  source = var.script_path
  etag   = filemd5(var.script_path)
}
resource "aws_glue_job" "transactions" {
  name              = "${var.name}-transactions"
  role_arn          = var.role_arn
  glue_version      = "5.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  timeout           = 15
  max_retries       = 0
  execution_property { max_concurrent_runs = 1 }
  command {
    name            = "glueetl"
    python_version  = "3"
    script_location = "s3://${var.bucket_name}/${aws_s3_object.job.key}"
  }
  default_arguments = {
    "--input"                     = "s3://${var.bucket_name}/bronze/transactions/"
    "--output"                    = "s3://${var.bucket_name}/demo"
    "--TempDir"                   = "s3://${var.bucket_name}/demo/tmp/"
    "--job-bookmark-option"       = "job-bookmark-disable"
    "--enable-metrics"            = "true"
  }
}
resource "aws_glue_catalog_database" "lake" {
  name = replace("${var.name}_lake", "-", "_")
}
resource "aws_glue_catalog_table" "gold" {
  name          = "channel_summary"
  database_name = aws_glue_catalog_database.lake.name
  table_type    = "EXTERNAL_TABLE"
  parameters    = { EXTERNAL = "TRUE", classification = "parquet" }
  storage_descriptor {
    location      = "s3://${var.bucket_name}/demo/gold/channel_summary/"
    input_format  = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"
    ser_de_info {
      serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe"
    }
    dynamic "columns" {
      for_each = { channel = "string", status = "string", transactions = "bigint", total_amount = "double" }
      content {
        name = columns.key
        type = columns.value
      }
    }
  }
}
output "job_name" { value = aws_glue_job.transactions.name }
output "database" { value = aws_glue_catalog_database.lake.name }
