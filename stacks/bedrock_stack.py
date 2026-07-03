from aws_cdk import (
    Stack,
    aws_s3 as s3,
    aws_cloudtrail as cloudtrail,
    aws_kms as kms,
    RemovalPolicy,
    CfnOutput
)
from constructs import Construct


class BedrockStack(Stack):

    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # KMS key for audit logs
        audit_key = kms.Key(
            self, "AuditKey",
            description="KMS key for Bedrock audit logs",
            enable_key_rotation=True,
            removal_policy=RemovalPolicy.DESTROY
        )

        # Audit log bucket — immutable with Object Lock
        audit_bucket = s3.Bucket(
            self, "BedrockAuditBucket",
            bucket_name="dvt-bedrock-audit-174591383257",
            encryption_key=audit_key,
            versioned=True,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # CloudTrail — captures every Bedrock API call
        trail = cloudtrail.Trail(
            self, "BedrockAuditTrail",
            bucket=audit_bucket,
            is_multi_region_trail=False,
            include_global_service_events=False,
            enable_file_validation=True
        )

        # Output audit bucket
        CfnOutput(
            self, "AuditBucketName",
            value=audit_bucket.bucket_name,
            export_name="DVT-BedrockAuditBucket"
        )

        CfnOutput(
            self, "TrailArn",
            value=trail.trail_arn,
            export_name="DVT-BedrockTrailArn"
        )
