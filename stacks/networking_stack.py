from aws_cdk import (
    Stack,
    aws_ec2 as ec2,
    aws_logs as logs,
    CfnOutput,
    RemovalPolicy
)
from constructs import Construct


class NetworkingStack(Stack):

    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # VPC — private only, no internet gateway
        # 3 private subnets across 3 availability zones
        self.vpc = ec2.Vpc(
            self, "DVTVpc",
            ip_addresses=ec2.IpAddresses.cidr("10.0.0.0/16"),
            max_azs=3,
            nat_gateways=0,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="private",
                    subnet_type=ec2.SubnetType.PRIVATE_ISOLATED,
                    cidr_mask=24
                )
            ]
        )

        # Security Group — controls inbound/outbound traffic
        self.sg = ec2.SecurityGroup(
            self, "DVTSecurityGroup",
            vpc=self.vpc,
            description="DVT Platform Security Group",
            allow_all_outbound=True
        )

        # Allow HTTPS inbound within VPC only
        self.sg.add_ingress_rule(
            peer=ec2.Peer.ipv4("10.0.0.0/16"),
            connection=ec2.Port.tcp(443),
            description="Allow HTTPS within VPC"
        )

        # VPC Endpoints — traffic stays inside AWS network
        # SageMaker API
        self.vpc.add_interface_endpoint(
            "SageMakerApiEndpoint",
            service=ec2.InterfaceVpcEndpointAwsService.SAGEMAKER_API,
            security_groups=[self.sg]
        )

        # SageMaker Runtime
        self.vpc.add_interface_endpoint(
            "SageMakerRuntimeEndpoint",
            service=ec2.InterfaceVpcEndpointAwsService.SAGEMAKER_RUNTIME,
            security_groups=[self.sg]
        )

        # S3 Gateway endpoint — free, no data charges
        self.vpc.add_gateway_endpoint(
            "S3Endpoint",
            service=ec2.GatewayVpcEndpointAwsService.S3
        )

        # VPC Flow Logs — capture all network traffic
        log_group = logs.LogGroup(
            self, "FlowLogsGroup",
            removal_policy=RemovalPolicy.DESTROY
        )

        self.vpc.add_flow_log(
            "FlowLog",
            destination=ec2.FlowLogDestination.to_cloud_watch_logs(log_group)
        )

        # Export VPC ID and subnet IDs for downstream stacks
        CfnOutput(
            self, "VpcId",
            value=self.vpc.vpc_id,
            export_name="DVT-VpcId"
        )

        CfnOutput(
            self, "SecurityGroupId",
            value=self.sg.security_group_id,
            export_name="DVT-SecurityGroupId"
        )
