import unittest

from bot.fixer import add_public_access_block, add_versioning, fix_public_acl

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


if __name__ == "__main__":
    unittest.main()