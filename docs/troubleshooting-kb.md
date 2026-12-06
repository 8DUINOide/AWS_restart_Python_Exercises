# Troubleshooting knowledge base

This is the running record for AWS re/Start labs, repository setup, and the Cloud Showcase. Entries under **Reported lab and repository issues** come from the supplied working notes. Entries under **Project planning corrections** were identified before AWS deployment; they are not incidents that have already occurred.

## Reported lab and repository issues

### AWS CLI and Bash placeholders

**Symptom:** A command containing an example such as `files/<sample-file>` or `--version-id <version-id>` fails with a Bash syntax or redirection error.

**Cause:** The angle brackets mark text to replace; they are not literal values. The shell interprets them as syntax.

**Fix:** Substitute the actual file name or ID before running the command. Quote values that could be interpreted specially, such as the S3 null version ID (`"null"`). Review any command containing deletion flags before running it.

### S3 `NoSuchBucket` from a mistyped bucket name

**Symptom:** `put-bucket-versioning` returned `NoSuchBucket` for `S3-manage-storage-bucket-1`.

**Cause:** The actual bucket name in the lab was `manage-storage-bucket-1`; the extra `S3-` prefix was not part of the bucket name.

**Fix:** Copy the exact bucket name from the S3 console or `aws s3 ls`. Bucket names are identifiers, not labels.

### S3 delete before versioning was enabled

**Symptom:** `list-object-versions` did not show a recoverable historical object, or requesting a `null` version returned `NoSuchVersion` after an object was deleted.

**Cause:** The object was deleted while the bucket was unversioned. Enabling versioning later does not recreate object history that was already permanently deleted.

**Fix:** Recover the file from its original archive or another backup, then upload it again after versioning is enabled. For example, restore the known file from the original archive with `unzip -o files.zip files/file2.txt -d files`, then sync the recovered content. Do not rely on versioning to recover an object deleted before versioning was turned on.

### S3 delete marker passed to `get-object`

**Symptom:** `get-object` returned `MethodNotAllowed` when given a version ID obtained from `list-object-versions`.

**Cause:** The selected ID belonged to a delete marker. A delete marker hides an object key; it is not a downloadable object version.

**Fix:** Inspect both the `Versions` and `DeleteMarkers` arrays from `list-object-versions`. Select a version from `Versions`, download that version, then upload or sync the restored file as a new current version. If `Versions` has no recoverable object, use a separate backup.

Example inspection command:

```bash
aws s3api list-object-versions --bucket manage-storage-bucket-1 --prefix files/file2.txt
```

Replace `ACTUAL_VERSION_ID` below with an ID listed under `Versions`:

```bash
aws s3api get-object --bucket manage-storage-bucket-1 --key files/file2.txt --version-id ACTUAL_VERSION_ID restored-file2.txt
```

### S3 object appeared under an unexpected prefix

**Symptom:** Listing `s3://manage-storage-bucket-1/files/files/` showed nothing after extracting an archive.

**Cause:** The archive itself already contained a `files/` directory. Extracting it into another local `files/` directory produced `files/files/` on disk.

**Fix:** Check the local directory tree and the S3 key prefix before syncing. For the supplied lab, the intended object prefix was `s3://manage-storage-bucket-1/files/`.

### EC2 snapshot request rate exceeded

**Symptom:** Repeated calls from `snapshotter_v2.py` returned `SnapshotCreationPerVolumeRateExceeded`.

**Cause:** Snapshot requests were sent too frequently for the same volume.

**Fix:** Space requests out. For automation, use bounded retries with exponential backoff and jitter, log each attempt, and stop retrying after a clear limit. Confirm the target volume before retrying so the script does not create unwanted snapshots.

### Git remote missing and push rejected

**Symptom:** `git push -u origin main` reported that `origin` was not a repository; after adding a remote, a later push was rejected because the remote branch already had commits.

**Cause:** A local `git init` had no `origin` configured, and the local and remote histories both had commits.

**Fix:** Check `git remote -v` and `git status` first. Add the intended remote, fetch it, and review both histories before integrating. The supplied notes used `git pull --rebase --allow-unrelated-histories origin main`; back up local work before using that approach and resolve conflicts deliberately before pushing.

### Nested repository and mixed Python files

**Symptom:** Repository integration surfaced loose Python files, `__pycache__`, and a nested repository in the Python area.

**Cause:** The workspace contains Python exercises alongside a nested Git repository at `Python Programming/.gitignore/Python-Projects`. The separate top-level `Python-Projects` category is currently empty.

**Fix:** Keep the nested repository separate unless there is a deliberate consolidation plan. Do not delete its `.git` metadata as a cleanup shortcut. Decide which Python files belong in the parent repository, ignore generated caches, and check `git status` before staging. The showcase index skips Git metadata and indexes the lab instructions and images only.

### Python executable alias failed during site generation

**Symptom:** In the current PowerShell environment, `python scripts/build_site.py` failed because `python.exe` could not be accessed.

**Cause:** The `python` command resolved to an unavailable executable in this shell, while the Windows Python launcher was available.

**Fix:** Run the build with `py -3 scripts/build_site.py`. The README and deployment guide now give this PowerShell form and the equivalent `python3` form for Git Bash or Linux.

### Browser blocked the lab index on a local file URL

**Symptom:** Opening `site/labs.html?category=Linux` directly showed `The lab index could not be loaded (Failed to fetch)`.

**Cause:** Browsers restrict JavaScript `fetch()` requests from `file://` pages, so the JSON manifest could not be read even though the page itself opened.

**Fix:** The build now writes `site/data/labs-manifest.js`; the source page loads this data as a local script, and the app resolves instruction and screenshot paths from the repository root. Build once with `py -3 scripts/build_site.py`, then open `site/labs.html` directly or serve the generated `dist/` folder over HTTP.

### Lab instructions and evidence needed a guided layout

**Symptom:** The lab browser linked to plain `.txt` files and placed screenshots in a separate gallery, so visitors could not follow the task and its captured result together.

**Cause:** The index stored asset paths but did not parse task headings, command blocks, notes, or figure descriptions.

**Fix:** The build now parses instruction text into sections, preserves all paragraphs, formats commands and notes, sorts numbered screenshots in capture order, and embeds them at task/result checkpoints. Source `Figure:` text is used as a caption when present. When no matching figure description exists, the image is associated with a task section by its position in the lab sequence. The original instruction file remains downloadable.

### Credential values appeared in lab screenshots

**Symptom:** A small set of CLI and IAM screenshots included access key material and a plaintext console password, alongside account identifiers.

**Cause:** The evidence was captured during the lab and had not been reviewed for sensitive values before adding it to the public showcase.

**Fix:** The site now uses documented redacted display copies for the affected screenshots and S3 lab instructions. The raw files are ignored and removed from the current Git index while remaining in the local lab archive. The build manifest points only to the display copies. Earlier Git commits still contain the original files; if those credentials were real, deactivate or delete the keys, change the exposed password, and remove the sensitive files from Git history before sharing that history. See [the source redaction log](screenshot-redactions.md).

## Project planning corrections

These points were found while translating the original project brief into an implementation plan. AWS resources have not been created by this project yet.

### The AWS root user cannot be deleted

**Correction:** An AWS account has a root user. Secure it with MFA, remove root access keys, keep its recovery details protected, and reserve it for tasks that require root credentials. Use IAM Identity Center or a trusted federation flow for routine human access, and short-lived least-privilege IAM roles for deployment. A role needs a trusted identity to assume it.

### S3 website endpoints do not provide HTTPS

**Correction:** S3 website hosting is an HTTP-only learning option and requires publicly readable website objects. For a public custom-domain site over HTTPS, keep the S3 bucket private and use CloudFront with Origin Access Control, a certificate in `us-east-1`, and Route 53 alias records. Do not publish private files to the S3 website bucket.

### The planned domain is not confirmed as owned

**Correction:** `www.cloudprojects.com` is the intended target, not a confirmed live domain. DNS can only be changed for a domain the project owner controls. Domain registration costs vary by TLD and are separate from website hosting.

### AWS Budgets notifications are not a spending cap

**Correction:** Budget notifications depend on billing data, which can be delayed. Charges can continue after an alert is sent. Configure alerts (planned thresholds: $10, $25, and $50), check actual usage regularly, and verify how the stated $100 credit applies to each service and charge.

## Add future fixes here

For each new issue, record the date, symptom or error, cause, the exact resolution, and how to prevent it. Label it as a confirmed issue or a planning note. Do not add credentials, access tokens, account IDs, or unredacted personal data to this log.
