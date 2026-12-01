import unittest

from bot.fixer import (
    add_public_access_block,
    add_versioning,
    enable_key_rotation,
    enable_log_validation,
    enable_point_in_time_recovery,
    enable_scan_on_push,
    fix_public_acl,
)

SAMPLE = '''resource "aws_s3_bucket" "app_data" {
  bucket = "demo"
}

resource "aws_s3_bucket_acl" "app_data_acl" {
  bucket = aws_s3_bucket.app_data.id
  acl    = "public-read"
}

resource "aws_s3_bucket_acl" "other_acl" {
  bucket = aws_s3_bucket.other.id
  acl    = "public-read"
}
'''

KMS_SAMPLE = '''resource "aws_kms_key" "app_key" {
  description = "demo"
}

resource "aws_kms_key" "other_key" {
  description = "other"
}
'''

TRAIL_SAMPLE = '''resource "aws_cloudtrail" "audit" {
  name = "t"
}

resource "aws_cloudtrail" "other" {
  name = "o"
}
'''

TABLE_SAMPLE = '''resource "aws_dynamodb_table" "orders" {
  name     = "orders"
  hash_key = "id"

  attribute {
    name = "id"
    type = "S"
  }
}

resource "aws_dynamodb_table" "other" {
  name     = "other"
  hash_key = "id"
}
'''

ECR_SAMPLE = '''resource "aws_ecr_repository" "app" {
  name = "app-images"
}

resource "aws_ecr_repository" "other" {
  name = "other-images"
}
'''


class FixerTest(unittest.TestCase):
    def test_public_acl_becomes_private(self):
        result = fix_public_acl(SAMPLE, "app_data")
        self.assertEqual(result.count('"private"'), 1)

    def test_acl_of_another_bucket_is_not_touched(self):
        result = fix_public_acl(SAMPLE, "app_data")
        self.assertEqual(result.count('"public-read"'), 1)
        self.assertIn("aws_s3_bucket.other.id", result)

    def test_versioning_is_added_once(self):
        once = add_versioning(SAMPLE, "app_data")
        self.assertIn('resource "aws_s3_bucket_versioning"', once)
        self.assertEqual(add_versioning(once, "app_data"), once)

    def test_public_access_block_is_added_once(self):
        once = add_public_access_block(SAMPLE, "app_data")
        self.assertIn('resource "aws_s3_bucket_public_access_block"', once)
        self.assertEqual(add_public_access_block(once, "app_data"), once)

    def test_key_rotation_is_added(self):
        result = enable_key_rotation(KMS_SAMPLE, "app_key")
        self.assertIn('description = "demo"\n  enable_key_rotation = true\n}', result)

    def test_other_key_is_not_touched(self):
        result = enable_key_rotation(KMS_SAMPLE, "app_key")
        self.assertEqual(result.count("enable_key_rotation"), 1)

    def test_rotation_false_becomes_true(self):
        text = 'resource "aws_kms_key" "k" {\n  enable_key_rotation = false\n}\n'
        result = enable_key_rotation(text, "k")
        self.assertIn("enable_key_rotation = true", result)
        self.assertNotIn("false", result)

    def test_key_rotation_is_added_once(self):
        once = enable_key_rotation(KMS_SAMPLE, "app_key")
        self.assertEqual(enable_key_rotation(once, "app_key"), once)

    def test_asymmetric_key_is_not_touched(self):
        text = 'resource "aws_kms_key" "k" {\n  customer_master_key_spec = "RSA_2048"\n}\n'
        self.assertEqual(enable_key_rotation(text, "k"), text)

    def test_log_validation_is_added(self):
        result = enable_log_validation(TRAIL_SAMPLE, "audit")
        self.assertIn('name = "t"\n  enable_log_file_validation = true\n}', result)

    def test_other_trail_is_not_touched(self):
        result = enable_log_validation(TRAIL_SAMPLE, "audit")
        self.assertEqual(result.count("enable_log_file_validation"), 1)

    def test_log_validation_false_becomes_true(self):
        text = 'resource "aws_cloudtrail" "t" {\n  enable_log_file_validation = false\n}\n'
        result = enable_log_validation(text, "t")
        self.assertIn("enable_log_file_validation = true", result)
        self.assertNotIn("false", result)

    def test_log_validation_is_added_once(self):
        once = enable_log_validation(TRAIL_SAMPLE, "audit")
        self.assertEqual(enable_log_validation(once, "audit"), once)

    def test_point_in_time_recovery_is_added(self):
        result = enable_point_in_time_recovery(TABLE_SAMPLE, "orders")
        self.assertIn("point_in_time_recovery {\n    enabled = true\n  }", result)

    def test_other_table_is_not_touched(self):
        result = enable_point_in_time_recovery(TABLE_SAMPLE, "orders")
        self.assertEqual(result.count("point_in_time_recovery"), 1)

    def test_point_in_time_recovery_false_becomes_true(self):
        text = (
            'resource "aws_dynamodb_table" "t" {\n'
            "  point_in_time_recovery {\n    enabled = false\n  }\n}\n"
        )
        result = enable_point_in_time_recovery(text, "t")
        self.assertIn("enabled = true", result)
        self.assertNotIn("false", result)

    def test_point_in_time_recovery_is_added_once(self):
        once = enable_point_in_time_recovery(TABLE_SAMPLE, "orders")
        self.assertEqual(enable_point_in_time_recovery(once, "orders"), once)

    def test_scan_on_push_is_added(self):
        result = enable_scan_on_push(ECR_SAMPLE, "app")
        self.assertIn(
            "image_scanning_configuration {\n    scan_on_push = true\n  }", result
        )

    def test_other_repository_is_not_touched(self):
        result = enable_scan_on_push(ECR_SAMPLE, "app")
        self.assertEqual(result.count("scan_on_push"), 1)

    def test_scan_on_push_false_becomes_true(self):
        text = (
            'resource "aws_ecr_repository" "r" {\n'
            "  image_scanning_configuration {\n    scan_on_push = false\n  }\n}\n"
        )
        result = enable_scan_on_push(text, "r")
        self.assertIn("scan_on_push = true", result)
        self.assertNotIn("false", result)

    def test_scan_on_push_is_added_once(self):
        once = enable_scan_on_push(ECR_SAMPLE, "app")
        self.assertEqual(enable_scan_on_push(once, "app"), once)


if __name__ == "__main__":
    unittest.main()