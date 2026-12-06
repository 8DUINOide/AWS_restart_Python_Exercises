# Sensitive source redactions

The public showcase includes a redacted copy for each listed source screenshot. The original lab files remain in the local archive and are excluded from future Git commits. The site build links only to the copies in `docs/redacted-screenshots/`.

The affected screenshots contained AWS access key IDs, secret access key values, a plaintext IAM console password, or account and user identifiers. Those values are covered with an opaque `REDACTED` label. The surrounding lab output remains visible so the evidence still supports the relevant task.

| Lab source screenshot | Public copy |
| --- | --- |
| `System Operations/168-[JAWS]-Activity - Install and Configure the AWS CLI/image (1).png` | `system-operations-168-user-overview.png` |
| `System Operations/168-[JAWS]-Activity - Install and Configure the AWS CLI/image (2).png` | `system-operations-168-access-keys.png` |
| `System Operations/168-[JAWS]-Activity - Install and Configure the AWS CLI/image (3).png` | `system-operations-168-cli-credentials.png` |
| `Servers/170-[JAWS]-Activity - Create a Website on S3/image.png` | `servers-170-cli-setup.png` |
| `Servers/170-[JAWS]-Activity - Create a Website on S3/image (2).png` | `servers-170-s3-permissions.png` |
| `Servers/170-[JAWS]-Activity - Create a Website on S3/image (3).png` | `servers-170-object-ownership.png` |

The S3 lab instruction file also had a plaintext password in a sample command. The public archive uses `Servers/170-[JAWS]-Activity - Create a Website on S3/170-[JAWS]-Activity - Create a Website on S3 (redacted).txt`; the raw instruction remains local and is excluded from future Git commits.

The redacted copies are included in Git so a clean clone can build the showcase without the raw files. To recreate them on Windows, the original local files must be present; then run `powershell -ExecutionPolicy Bypass -File scripts/redact_sensitive_screenshots.ps1` and review the outputs before rebuilding.

The source images and S3 lab instruction had already been committed before this review. Redacting the current display copies does not erase earlier Git history. If those credentials were real, deactivate or delete the exposed access keys, change the exposed console password, and remove the sensitive material from Git history before publishing or continuing to share that history.
