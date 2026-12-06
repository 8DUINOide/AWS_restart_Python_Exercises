# Build and deployment guide

This guide prepares the showcase for deployment. It does not create AWS resources or change DNS. Confirm the AWS account, region, credits, budget alerts, and domain ownership before provisioning anything.

## 1. Secure account access

1. Keep the AWS root user. It cannot be deleted.
2. Sign in as root only for root-only account tasks; enable MFA and remove any root access keys.
3. Set up a daily user through IAM Identity Center or another federation provider. Use short-lived credentials and least-privilege roles.
4. Create a deployment role that can upload only to the intended site bucket. Do not put credentials in this repository.
5. In Billing, verify the available credit, expiry, and eligibility. Create AWS Budgets alerts before provisioning. Budget notifications are delayed alerts, not spending limits.

## 2. Build and preview

From the repository root:

```powershell
py -3 scripts/build_site.py
py -3 -m http.server 8080 --directory dist
```

On Git Bash or Linux, use `python3` in place of `py -3`.

Open `http://localhost:8080`. After building, the source pages at `site/index.html` and `site/labs.html` can also be opened directly from File Explorer. The build creates `docs/labs-manifest.json` and `dist/`, which contains the pages, troubleshooting documentation, all indexed `.txt` files, and every indexed screenshot. Inspect the rendered pages and review screenshots for sensitive account or personal information before publishing.

The existing portfolio is separate from this showcase. Add the deployed showcase as a project there using [the copy-ready portfolio card](portfolio-card.md).

## 3. Choose the hosting mode

### Learning stage: S3 website endpoint (HTTP only)

Use this only when the learning goal is specifically S3 static website hosting. S3 website endpoints do not support HTTPS. A website bucket must allow public reads, so upload only content intended for everyone. A Route 53 alias can point to the S3 website endpoint; the bucket name must match the domain or subdomain, such as `www.cloudprojects.com`.

### Public site: private S3 plus CloudFront (HTTPS)

For a public portfolio showcase, use a private S3 bucket as the origin and CloudFront Origin Access Control to grant CloudFront access. Request an ACM certificate for the hostname in `us-east-1`, add the hostname and certificate to the CloudFront distribution, and create Route 53 alias records to the distribution. This serves S3 content over HTTPS while keeping direct public bucket access disabled.

The planned showcase address is `www.cloudprojects.com`. First confirm that the project owner controls the domain and use Route 53 as its DNS service. If the domain is not owned, use a domain already controlled by the portfolio owner. Domain registration costs are separate from hosting and vary by TLD.

## 4. Publish the generated files

After confirming the identity, account, region, bucket, and hosting mode, upload the contents of `dist/` to the selected bucket. For AWS CLI use, authenticate with the approved temporary role or federation profile. Preview the target and changes before using a command that removes remote objects. Never run a broad `sync --delete` against an unverified bucket or prefix.

For an S3 website bucket configured for HTTP learning, the bucket policy must allow public `s3:GetObject`. For CloudFront with a private origin, keep Block Public Access enabled and configure the OAC bucket policy for the specific distribution. Do not mix these access models.

## 5. DNS and monitoring

- Create Route 53 records only after the distribution or S3 website endpoint is ready and the domain is delegated to the intended hosted zone.
- For the CloudFront design, use Route 53 alias A/AAAA records for the distribution. Wait for certificate validation and DNS propagation.
- Use CloudFront standard metrics for request counts and error rates. Add a CloudWatch alarm only if it provides a useful signal, and check alarm/metric pricing first.
- Review AWS Budgets and actual billing regularly. Email alerts can arrive after costs have accrued; they do not cap charges.

## 6. Teardown after a temporary lab

If the project is only a temporary exercise, remove the CloudFront distribution after disabling it and waiting for the change to deploy, then remove objects and the S3 bucket, unused Route 53 hosted zone, unused alarms/log groups, and any other resources created for the exercise. Keep the registered domain only if you intend to renew it. Check the Billing console for remaining resources and charges.
