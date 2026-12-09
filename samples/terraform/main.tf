terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

# ---------- S3: no encryption, no versioning, public ACL ----------
resource "aws_s3_bucket" "app_data" {
  bucket = "student-project-app-data"
}

resource "aws_s3_bucket_acl" "app_data_acl" {
  bucket = aws_s3_bucket.app_data.id
  acl    = "private"
}

# ---------- Security group: SSH open to the whole internet ----------
resource "aws_security_group" "web_sg" {
  name        = "web-sg"
  description = "Web server security group"

  ingress {
    description = "SSH from anywhere"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# ---------- IAM: wildcard permissions ----------
resource "aws_iam_policy" "too_broad" {
  name = "too-broad-policy"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "*"
        Resource = "*"
      }
    ]
  })
}

# ---------- KMS: key rotation is off ----------
resource "aws_kms_key" "app_key" {
  description = "Sample key without rotation"
  enable_key_rotation = true
}

# ---------- CloudTrail: log file validation is off ----------
resource "aws_cloudtrail" "audit" {
  name           = "audit-trail"
  s3_bucket_name = aws_s3_bucket.app_data.id
  enable_log_file_validation = true
}

# ---------- DynamoDB: no point-in-time recovery ----------
resource "aws_dynamodb_table" "orders" {
  name         = "orders"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  point_in_time_recovery {
    enabled = true
  }
}

# ---------- ECR: no scan on push ----------
resource "aws_ecr_repository" "app" {
  name = "app-images"

  image_scanning_configuration {
    scan_on_push = true
  }
}

# Added by safe-fix-iac-bot (CKV2_AWS_6)
resource "aws_s3_bucket_public_access_block" "app_data_pab" {
  bucket = aws_s3_bucket.app_data.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Added by safe-fix-iac-bot (CKV_AWS_21)
resource "aws_s3_bucket_versioning" "app_data_versioning" {
  bucket = aws_s3_bucket.app_data.id

  versioning_configuration {
    status = "Enabled"
  }
}
