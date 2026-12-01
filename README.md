# safe-fix-iac-bot

A small bot that scans Terraform for security problems and decides which ones are safe to fix automatically and which need a person.

## How it works

1. **Scan:** Checkov scans the Terraform files and writes a JSON report.
2. **Triage:** each finding is sorted into `auto-fix` or `human-review`, with a reason.
3. **Report:** the findings that need a person are written into a readable review report.
4. **Fix:** for the `auto-fix` findings only, the bot proposes changes to the Terraform file and shows a before/after diff.
5. **Pull request:** a manual GitHub workflow applies the safe fixes and opens a pull request. The description is the review report.
6. **Verify:** a LocalStack test deploys the S3 resources before and after the fixes and checks the result.
7. **Automate:** GitHub Actions runs the tests, scan, triage, report and a fixer dry run on every push.

## The safety rules

- A check is only auto-fixed if its rule says the fix is simple and safe. Anything else goes to a person.
- A check the bot does not recognise always goes to a person.
- If a website is configured in the same folder, the public-access fixes go to a person, because public access may be intended.
- The fixer shows a diff first and changes nothing unless it is run with `--apply`.
- Running the fixer twice never adds a fix twice.
- The bot never merges anything. It only opens a pull request for a person to review.

## What it decides on the sample file

The sample in `samples/terraform/main.tf` is insecure on purpose. Checkov finds 23 problems.

| Decision | Count | Examples |
|---|---|---|
| Auto-fix | 4 | S3 versioning, public read ACL, public access block, KMS key rotation |
| Human review | 19 | KMS encryption, KMS key policy, SSH open to the internet, wildcard IAM permissions |

After the fixes are applied, Checkov reports 19 failed checks, which are exactly the human-review ones.

## Project layout

| Path | Purpose |
|---|---|
| `bot/rules.py` | Which check IDs are auto-fix or human review, and why |
| `bot/triage.py` | Reads the Checkov JSON and sorts the findings |
| `bot/report.py` | Writes the human review report as Markdown |
| `bot/fixer.py` | Applies the four safe fixes and prints a diff |
| `tests/` | Unit tests for triage, the report and the fixer |
| `.github/workflows/safe-fix.yml` | Runs tests, scan, triage, report and a fixer dry run on every push |
| `.github/workflows/safe-fix-pr.yml` | Manual button: applies the safe fixes and opens a pull request |
| `.github/workflows/safe-fix-localstack.yml` | Manual button: deploys the S3 resources to LocalStack before and after the fixes and checks them |

## Run it locally

    pip install -r requirements.txt
    python -m checkov.main -d samples/terraform -o json --output-file-path reports --soft-fail --quiet
    python -m bot.triage reports/results_json.json
    python -m bot.report reports/results_json.json
    python -m bot.fixer reports/results_json.json
    python -m unittest discover -s tests -t . -v

Add `--apply` to the fixer command to write the changes to the file.

## GitHub workflows

- **safe-fix** runs automatically on every push and pull request.
- **safe-fix-pr** is started by hand from the Actions tab. It needs the setting *Allow GitHub Actions to create and approve pull requests* (Settings, Actions, General).
- **safe-fix-localstack** is started by hand from the Actions tab. It needs a repository secret named `LOCALSTACK_AUTH_TOKEN`, which is a free CI token from app.localstack.cloud.

## Limits

- Fixes cover S3 buckets and KMS key rotation so far.
- The fixer expects the bucket ACL to be a separate `aws_s3_bucket_acl` resource.
- The LocalStack test checks the S3 fixes against an AWS emulator, not real AWS. It does not deploy the IAM policy, the security group or the KMS key. The KMS fix is covered by unit tests and the Checkov scan.
- The LocalStack account used here is on a trial that runs to 1 January 2027.
- This is a learning project, not a production tool.