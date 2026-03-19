terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ca-central-1"
  profile = "lab"
}

resource "aws_s3_bucket" "example" {
  bucket = "my-enterprise-bucket-example"
}

module "lifecycle" {
  source    = "./s3_lifecycle"
  bucket_id = aws_s3_bucket.example.id

  lifecycle_rules = [
    {
      id          = "logs-tiering"
      enabled     = true
      prefix      = "logs/"

      transition = [
        {
          days          = 30
          storage_class = "STANDARD_IA"
        },
        {
          days          = 90
          storage_class = "GLACIER"
        }
      ]
    },
    {
      id          = "logs-expiration"
      enabled     = true
      prefix      = "logs-data/"
      expiration_days = 1
      noncurrent_version_expiration_days=1
    }
        
  ]
}

data "aws_caller_identity" "current" {}
data "aws_iam_policy_document" "self_assume" {
  statement {
    effect = "Allow"

    principals {
      type        = "AWS"
      identifiers = ["arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"]
    }

    actions = ["sts:AssumeRole"]

    condition {
      test     = "StringEquals"
      variable = "aws:PrincipalArn"
      values   = ["arn:aws:iam::${data.aws_caller_identity.current.account_id}:role/self-assumable-role"]
    }
  }
}

resource "aws_iam_role" "self_assumable" {
  name               = "self-assumable-role"
  assume_role_policy = data.aws_iam_policy_document.self_assume.json
}


