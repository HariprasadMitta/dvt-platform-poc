from aws_cdk import (
    Stack,
    aws_sagemaker as sagemaker,
    aws_ec2 as ec2,
    RemovalPolicy,
    Fn,
    CfnOutput
)
from constructs import Construct


class SageMakerStack(Stack):

    def __init__(self, scope: Construct, id: str, 
                 vpc: ec2.Vpc, **kwargs):
        super().__init__(scope, id, **kwargs)

        # Import SageMaker role from IamStack
        sagemaker_role_arn = Fn.import_value("DVT-SageMakerRoleArn")

        # Get subnet IDs directly from VPC object
        subnet_ids = [
            subnet.subnet_id 
            for subnet in vpc.isolated_subnets
        ]

        # Get security group ID
        sg_id = Fn.import_value("DVT-SecurityGroupId")

        # SageMaker Domain — VPC only, IAM auth
        domain = sagemaker.CfnDomain(
            self, "DVTSageMakerDomain",
            domain_name="dvt-sagemaker-dev",
            auth_mode="IAM",
            vpc_id=vpc.vpc_id,
            subnet_ids=subnet_ids,
            default_user_settings=sagemaker.CfnDomain.UserSettingsProperty(
                execution_role=sagemaker_role_arn,
                security_groups=[sg_id]
            ),
            app_network_access_type="VpcOnly"
        )

        # Output domain ID
        CfnOutput(
            self, "DomainId",
            value=domain.attr_domain_id,
            export_name="DVT-SageMakerDomainId"
        )
