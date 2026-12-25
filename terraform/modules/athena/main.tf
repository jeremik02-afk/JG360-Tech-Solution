variable "name" { type = string }
variable "bucket_name" { type = string }
resource "aws_athena_workgroup" "analytics" {
  name = "${var.name}-analytics"
  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true
    bytes_scanned_cutoff_per_query     = 100000000
    result_configuration {
      output_location = "s3://${var.bucket_name}/athena-results/"
      encryption_configuration { encryption_option = "SSE_S3" }
    }
  }
}
output "workgroup" { value = aws_athena_workgroup.analytics.name }
