from aws_cdk import (
    Stack,
    aws_s3 as s3,
    aws_kms as kms,
    aws_glue as glue,
    RemovalPolicy,
    CfnOutput,
    Fn
)
from constructs import Construct


class DataPlatformStack(Stack):

    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # Import Glue role from IAM stack
        glue_role_arn = Fn.import_value("DVT-GlueRoleArn")

        # Loop through 3 layers — Bronze, Silver, Gold
        # Without CDK: 3x copy-paste YAML = 300+ lines
        # With CDK: one loop = 3 complete layers
        layers = ["bronze", "silver", "gold"]

        for layer in layers:

            # KMS key per layer — encryption isolation
            key = kms.Key(
                self, f"Key-{layer}",
                description=f"KMS key for {layer} layer",
                enable_key_rotation=True,
                removal_policy=RemovalPolicy.DESTROY
            )

            # S3 bucket — encrypted, versioned, never public
            bucket = s3.Bucket(
                self, f"Bucket-{layer}",
                bucket_name=f"dvt-{layer}-174591383257",
                encryption_key=key,
                versioned=True,
                block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
                removal_policy=RemovalPolicy.DESTROY,
                auto_delete_objects=True
            )

            # Glue database for this layer
            database = glue.CfnDatabase(
                self, f"GlueDb-{layer}",
                catalog_id=self.account,
                database_input=glue.CfnDatabase.DatabaseInputProperty(
                    name=f"dvt_{layer}_db",
                    description=f"DVT {layer} layer database"
                )
            )

            # Export bucket name
            CfnOutput(
                self, f"BucketName-{layer}",
                value=bucket.bucket_name,
                export_name=f"DVT-{layer}-bucket"
            )
