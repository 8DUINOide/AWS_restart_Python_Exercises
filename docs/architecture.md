# Architecture and cost plan

## Planned public site

The showcase is a static website. Visitors do not need an application server or database to browse it. The planned showcase address is `www.cloudprojects.com`; it is not a confirmed live endpoint. The existing portfolio is hosted separately at [8duinoide.github.io/portfolio](https://8duinoide.github.io/portfolio/).

```mermaid
flowchart LR
    Visitor[Browser] --> R53[Route 53 DNS]
    R53 --> CF[CloudFront distribution]
    CF -->|OAC, private origin| Bucket[Amazon S3 bucket]
    CF -. delivery metrics .-> CW[Amazon CloudWatch]
    Budgets[AWS Budgets] -. threshold alerts .-> Owner[Owner email]
```

| Component | Purpose | Cost notes |
| --- | --- | --- |
| Amazon S3 | Stores the HTML, CSS, JavaScript, lab instructions, and screenshots. | Storage, requests, and data transfer depend on region, size, and traffic. Keep screenshots to the required resolution and review the calculator before launch. |
| Amazon CloudFront | Serves the site over HTTPS and keeps the S3 origin private with Origin Access Control. | Requests and data transfer are usage-based. Confirm current pricing and free-tier eligibility for the account. |
| Amazon Route 53 | Hosts DNS records for a domain the owner controls. | AWS currently lists public hosted zones at $0.50/month for the first 25 zones. Standard DNS query charges may apply; eligible alias queries to AWS services are not charged. Domain registration is separate and varies by TLD. |
| Amazon CloudWatch | Can monitor CloudFront delivery metrics and optional alarms. | Basic service metrics may be available without extra metric charges; custom metrics, logs, dashboards, and alarms can incur charges. Enable only what is useful and check current pricing. |
| AWS Budgets | Sends cost or forecast notifications. | Budgets without actions are currently free. Notifications are delayed with billing data and do not stop usage. |

Prices and free-tier eligibility change. Check the official price pages and the [AWS Pricing Calculator](https://calculator.aws/) immediately before provisioning. The values above do not estimate a particular month of storage, traffic, CloudFront requests, taxes, or domain registration.

## S3 website endpoint learning stage

The S3 static website hosting feature is useful for learning the website endpoint, index document, and Route 53 alias flow. That endpoint is HTTP only and requires public-read access to the website content. Do not place private material in that bucket. The lab instructions in [deployment.md](deployment.md) distinguish this from the preferred public HTTPS design.

For a public portfolio project, keep the bucket private and use CloudFront with the regular S3 origin endpoint and Origin Access Control. Attach an ACM certificate in `us-east-1`, then create Route 53 alias records to the CloudFront distribution. Do not configure CloudFront to use the S3 website endpoint as the origin when the bucket is intended to remain private.

## Identity and account access

- AWS accounts have a root user. It cannot be deleted. Secure it with MFA, keep its recovery email and phone current, and remove any root access keys.
- Create a daily administrative identity through IAM Identity Center or a trusted federation provider. Use temporary credentials and least privilege.
- Use an IAM role for deployment automation, with a narrow trust policy and only the needed S3 upload permissions. A human or workload assumes the role using an approved identity flow.
- Do not store AWS access keys in this repository, in the website, or in shell scripts.

## $100 credit guardrails

1. Confirm the actual credit amount, expiry date, eligible services, and whether charges can be billed after credits run out.
2. Before creating resources, set AWS Budgets notifications at $10, $25, and $50, plus forecast notifications if available. Use email notifications and confirm the recipient.
3. Check the Billing console and Cost Explorer regularly. Budget data can lag actual usage; an alert is not a hard cap.
4. Confirm the owner controls the domain used for the showcase. If registering a new domain, check the TLD-specific registration and renewal charges separately from the credit.
5. Keep the site static. Avoid EC2, RDS, NAT Gateway, detailed S3 request logging, and custom CloudWatch metrics unless a specific learning objective needs them.
6. After experiments, remove unused distributions, buckets, hosted zones, alarms, logs, and certificates where applicable. Retain only resources that are intentionally in use.

## Official AWS references

- [Root user best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-best-practices.html)
- [S3 website hosting and HTTPS limitation](https://docs.aws.amazon.com/AmazonS3/latest/userguide/HostingWebsiteOnS3Setup.html)
- [Route 53 routing to S3](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/RoutingToS3Bucket.html)
- [Route 53 pricing](https://aws.amazon.com/route53/pricing/)
- [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/)
- [AWS Budgets pricing](https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/)
- [AWS Budgets and cost monitoring delays](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)
