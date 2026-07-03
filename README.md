# DVT AWS Platform Engineering — POC

Enterprise-grade AWS platform built using Python CDK.
Deployed to af-south-1 (Cape Town) · Account: 174591383257

## Architecture

Six interconnected CDK stacks deployed in order:

| Stack | Description |
|-------|-------------|
| dvt-networking-dev | Private VPC, 3 subnets, security groups, VPC endpoints, flow logs |
| dvt-iam-dev | Least-privilege IAM roles with explicit Deny statements |
| dvt-data-platform-dev | Bronze/Silver/Gold medallion architecture with KMS + Glue |
| dvt-sagemaker-dev | SageMaker Unified Studio, VPC-only, IAM Identity Center SSO |
| dvt-bedrock-dev | Claude on Bedrock, audit S3 with Object Lock, CloudTrail |
| dvt-cicd-dev | CodeCommit, CodeBuild (cdk synth), CodePipeline |

## Key Design Principles

- Governance-first — SCPs applied before any workload deployed
- Private by default — No internet gateway, all traffic via VPC endpoints
- Least-privilege IAM — Explicit Deny on every role
- Immutable audit trail — CloudTrail with S3 Object Lock
- 100% Infrastructure as Code — No manual console changes

## Deployment Order

NetworkingStack → IamStack → DataPlatformStack → SageMakerStack → BedrockStack → CiCdStack

## Prerequisites

python3 -m venv .venv
source .venv/bin/activate
pip install aws-cdk-lib constructs
cdk bootstrap aws://174591383257/af-south-1

## Deploy All Stacks

cdk deploy --all --require-approval never

## Stack Outputs

- VPC ID: DVT-VpcId
- Security Group ID: DVT-SecurityGroupId
- SageMaker Role ARN: DVT-SageMakerRoleArn
- Glue Role ARN: DVT-GlueRoleArn
- Bedrock Role ARN: DVT-BedrockRoleArn
- SageMaker Domain ID: DVT-SageMakerDomainId
- Bedrock Audit Bucket: DVT-BedrockAuditBucket

## Author

Hariprasad Mitta — Enterprise Cloud & AI Solutions Architect
DVT AWS Platform Engineer POC — 2026
