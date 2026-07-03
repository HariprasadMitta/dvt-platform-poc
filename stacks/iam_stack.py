from aws_cdk import (
    Stack,
    aws_iam as iam,
    CfnOutput
)
from constructs import Construct


class IamStack(Stack):

    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # SageMaker execution role
        self.sagemaker_role = iam.Role(
            self, "SageMakerRole",
            assumed_by=iam.ServicePrincipal("sagemaker.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AmazonSageMakerFullAccess"
                )
            ]
        )

        # Explicit Deny — cannot make S3 public
        self.sagemaker_role.add_to_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                actions=[
                    "s3:PutBucketAcl",
                    "s3:PutBucketPublicAccessBlock"
                ],
                resources=["*"]
            )
        )

        # Glue ETL role
        self.glue_role = iam.Role(
            self, "GlueRole",
            assumed_by=iam.ServicePrincipal("glue.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSGlueServiceRole"
                )
            ]
        )

        # Bedrock role — invoke Claude only
        self.bedrock_role = iam.Role(
            self, "BedrockRole",
            assumed_by=iam.ServicePrincipal("sagemaker.amazonaws.com")
        )
        self.bedrock_role.add_to_policy(
            iam.PolicyStatement(
                actions=["bedrock:InvokeModel"],
                resources=[
                    "arn:aws:bedrock:af-south-1::foundation-model/anthropic.claude*"
                ]
            )
        )

        # Exports
        CfnOutput(
            self, "SageMakerRoleArn",
            value=self.sagemaker_role.role_arn,
            export_name="DVT-SageMakerRoleArn"
        )

        CfnOutput(
            self, "GlueRoleArn",
            value=self.glue_role.role_arn,
            export_name="DVT-GlueRoleArn"
        )

        CfnOutput(
            self, "BedrockRoleArn",
            value=self.bedrock_role.role_arn,
            export_name="DVT-BedrockRoleArn"
        )
