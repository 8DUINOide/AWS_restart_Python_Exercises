# Agent Guide: AWS re/Start Cloud Showcase

## Goal

Maintain a static learning showcase for the AWS re/Start labs in this repository. The site indexes the lab instructions and screenshots, records troubleshooting notes, and is prepared for an S3, Route 53, and CloudWatch deployment at `www.cloudprojects.com` once the domain and AWS account are ready.

## Repository rules

- Treat the lab folders as source material. Do not rename, rewrite, or delete their instructions, screenshots, or student exercises as part of site work.
- Generate `docs/labs-manifest.json` and the deployable `dist/` site with `py -3 scripts/build_site.py` in PowerShell or `python3 scripts/build_site.py` in Git Bash/Linux after changing the indexer, site, docs, or lab assets.
- The website build includes the `.txt` instructions and raster screenshots found in lab category folders. Keep the asset list complete and exclude Git metadata, caches, `dist/`, and the site source itself.
- Do not add dependencies for the static site without a clear need. Prefer plain HTML, CSS, JavaScript, and the Python standard library.
- Keep links relative so the site works on S3, CloudFront, GitHub, and a local preview.
- Keep the showcase independent from the portfolio site. The owner will add it as a project to the existing portfolio; maintain the copy-ready listing in `docs/portfolio-card.md`.
- Keep `site/data/labs-manifest.js` generated from the JSON manifest. It lets the source site run from a `file://` URL where browser fetch requests are blocked.
- Parse instructions into task sections while preserving their full text. Present commands and notes with readable formatting, use source `Figure:` captions when available, and associate every screenshot with its task/result context in natural filename order. Keep the original `.txt` as a download.

## Security and account access

- Never add credentials, access keys, session tokens, private certificates, or account-specific identifiers to the repository or website.
- The AWS account root user cannot be deleted. Keep it for account recovery and root-only tasks, enable MFA, remove any root access keys, and do not use it for routine work.
- Use IAM Identity Center or another federation flow for a human operator, and short-lived, least-privilege IAM roles for deployments and workloads. A role must be assumed through a trusted identity; it is not a replacement root login.
- Review screenshots and instructions for credentials, personal data, or account details before publishing them publicly. Do not silently edit the source evidence; redact a copy if needed and document the decision.
- If an image or instruction needs redaction, keep the source in the local archive, exclude it from Git and the deploy bundle, and make the generated manifest point to the documented redacted copy.
- Never run a deployment or AWS resource-creation command unless the user has explicitly requested that specific change in the current task. Show the target account, region, bucket, domain, and expected cost before any potentially billable operation.

## Cost limits and deployment design

- Keep the showcase static. Do not add always-on EC2, RDS, NAT gateways, or other compute to serve it.
- Treat the stated $100 credit as a planning limit, not a guarantee of free hosting. Check the account's credit balance, expiry, eligibility, current regional prices, and domain charges before provisioning.
- AWS Budgets notifications are alerts, not a hard spending cap, and billing data can arrive late. Use alerts and review actual charges; do not promise that they prevent overspend.
- S3 website endpoints support HTTP only. For a public HTTPS site, use a private S3 bucket as the CloudFront origin, Origin Access Control, an ACM certificate in `us-east-1`, and Route 53 alias records. A direct S3 website endpoint is an HTTP-only learning option and requires public-read access.
- Do not claim that `www.cloudprojects.com` is owned or configured. Treat it as the planned showcase address until registration and DNS setup are complete.
- Avoid enabling detailed request logging, custom metrics, or paid add-ons by default. Estimate and explain their cost before enabling them.

## Documentation quality

- Index every lab instruction `.txt` file and every screenshot image in the category folders. Keep the generated totals in the manifest.
- Distinguish confirmed lab issues from planning notes and unverified assumptions in the troubleshooting knowledge base.
- Record each new build or AWS issue with the symptom, cause, resolution, and any prevention steps. Never present a planned safeguard as an incident that already happened.
- Keep setup commands copyable in PowerShell and Bash. Use clear replacement values and warn before destructive commands such as `aws s3 sync --delete`.
- Summarize changed files, generated asset totals, missing inputs, and any AWS action still requiring the user's account or domain.
