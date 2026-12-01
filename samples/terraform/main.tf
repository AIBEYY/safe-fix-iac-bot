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
  acl    = "public-read"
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
}

# ---------- CloudTrail: log file validation is off ----------
resource "aws_cloudtrail" "audit" {
  name           = "audit-trail"
  s3_bucket_name = aws_s3_bucket.app_data.id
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
}

# ---------- ECR: no scan on push ----------
resource "aws_ecr_repository" "app" {
  name = "app-images"
}