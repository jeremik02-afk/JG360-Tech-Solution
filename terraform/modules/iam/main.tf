variable "name" { type = string }
variable "bucket_arn" { type = string }
resource "aws_iam_role" "glue" {
  name = "${var.name}-glue"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "glue.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}
resource "aws_iam_role_policy" "lake" {
  role = aws_iam_role.glue.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["s3:GetBucketLocation", "s3:ListBucket"], Resource = var.bucket_arn },
      { Effect = "Allow", Action = ["s3:GetObject"], Resource = ["${var.bucket_arn}/bronze/*", "${var.bucket_arn}/scripts/*", "${var.bucket_arn}/demo/*"] },
      { Effect = "Allow", Action = ["s3:PutObject", "s3:DeleteObject", "s3:AbortMultipartUpload"], Resource = "${var.bucket_arn}/demo/*" },
      { Effect = "Allow", Action = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"], Resource = "arn:aws:logs:*:*:log-group:/aws-glue/*" }
    ]
  })
}
output "role_arn" { value = aws_iam_role.glue.arn }
