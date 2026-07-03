import aws_cdk as cdk
from stacks.networking_stack import NetworkingStack
from stacks.iam_stack import IamStack
from stacks.data_platform_stack import DataPlatformStack
from stacks.sagemaker_stack import SageMakerStack
from stacks.bedrock_stack import BedrockStack
from stacks.cicd_stack import CiCdStack

app = cdk.App()

env = cdk.Environment(
    account="174591383257",
    region="af-south-1"
)

networking = NetworkingStack(app, "dvt-networking-dev", env=env)
iam = IamStack(app, "dvt-iam-dev", env=env)
data = DataPlatformStack(app, "dvt-data-platform-dev", env=env)
sagemaker = SageMakerStack(
    app, "dvt-sagemaker-dev",
    vpc=networking.vpc,
    env=env
)
bedrock = BedrockStack(app, "dvt-bedrock-dev", env=env)
cicd = CiCdStack(app, "dvt-cicd-dev", env=env)

app.synth()
