"""Triage rules: what the bot may fix, and what a person must check."""

AUTO_FIX = "auto-fix"
HUMAN_REVIEW = "human-review"

# check ID: (decision, reason)
RULES = {
    # S3 bucket
    "CKV_AWS_21": (AUTO_FIX, "Turning on versioning only adds a setting."),
    "CKV_AWS_20": (AUTO_FIX, "Public read access can be removed."),
    "CKV2_AWS_6": (AUTO_FIX, "A public access block can be added."),
    "CKV_AWS_145": (HUMAN_REVIEW, "A KMS key and its policy must be chosen."),
    "CKV_AWS_18": (HUMAN_REVIEW, "Logging needs a target bucket."),
    "CKV_AWS_144": (HUMAN_REVIEW, "Replication needs a second region and a role."),
    "CKV2_AWS_61": (HUMAN_REVIEW, "Someone must decide how long to keep data."),
    "CKV2_AWS_62": (HUMAN_REVIEW, "Notifications need a destination."),

    # KMS key
    "CKV_AWS_7": (AUTO_FIX, "Key rotation is an in-place setting with no downtime."),
    "CKV2_AWS_64": (HUMAN_REVIEW, "A person must write the key policy."),

    # CloudTrail
    "CKV_AWS_36": (AUTO_FIX, "Log file validation only adds tamper detection."),
    "CKV_AWS_35": (HUMAN_REVIEW, "A KMS key must be chosen for the logs."),
    "CKV_AWS_67": (HUMAN_REVIEW, "Covering all regions changes cost and scope."),
    "CKV_AWS_252": (HUMAN_REVIEW, "An SNS topic must be chosen."),
    "CKV2_AWS_10": (HUMAN_REVIEW, "CloudWatch Logs needs a log group and a role."),

    # DynamoDB table
    "CKV_AWS_28": (AUTO_FIX, "Point-in-time recovery is an in-place backup setting, with a small storage cost."),
    "CKV_AWS_119": (HUMAN_REVIEW, "A KMS key must be chosen."),

    # ECR repository
    "CKV_AWS_163": (AUTO_FIX, "Scan on push only adds scanning."),
    "CKV_AWS_51": (HUMAN_REVIEW, "Immutable tags can break workflows that reuse tags."),
    "CKV_AWS_136": (HUMAN_REVIEW, "A KMS key must be chosen."),

    # Security group
    "CKV_AWS_23": (HUMAN_REVIEW, "A person should write the rule description."),
    "CKV_AWS_24": (HUMAN_REVIEW, "The bot cannot know who needs SSH access."),
    "CKV_AWS_382": (HUMAN_REVIEW, "The bot cannot know which outbound traffic is needed."),
    "CKV2_AWS_5": (HUMAN_REVIEW, "A person must decide what uses this group."),

    # IAM policy
    "CKV_AWS_62": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV_AWS_63": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV_AWS_286": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV_AWS_287": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV_AWS_288": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV_AWS_289": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV_AWS_290": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV_AWS_355": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
    "CKV2_AWS_40": (HUMAN_REVIEW, "The bot cannot know which permissions are needed."),
}