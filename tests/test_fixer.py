import unittest

from bot.fixer import (
    add_public_access_block,
    add_versioning,
    enable_key_rotation,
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


if __name__ == "__main__":
    unittest.main()