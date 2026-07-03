from aws_cdk import (
    Stack,
    aws_codecommit as codecommit,
    aws_codebuild as codebuild,
    aws_codepipeline as pipeline,
    aws_codepipeline_actions as actions,
    aws_s3 as s3,
    RemovalPolicy,
    CfnOutput
)
from constructs import Construct


class CiCdStack(Stack):

    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # CodeCommit repository — source of truth
        repo = codecommit.Repository(
            self, "DVTPlatformRepo",
            repository_name="dvt-platform-iac",
            description="DVT Platform IaC repository"
        )

        # S3 artifact bucket
        artifact_bucket = s3.Bucket(
            self, "ArtifactBucket",
            bucket_name=f"dvt-pipeline-artifacts-174591383257",
            versioned=True,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # CodeBuild — runs cdk synth
        build_project = codebuild.PipelineProject(
            self, "DVTBuild",
            build_spec=codebuild.BuildSpec.from_object({
                "version": "0.2",
                "phases": {
                    "install": {
                        "commands": [
                            "npm install -g aws-cdk",
                            "pip install -r requirements.txt"
                        ]
                    },
                    "build": {
                        "commands": [
                            "cdk synth"
                        ]
                    }
                },
                "artifacts": {
                    "base-directory": "cdk.out",
                    "files": ["**/*"]
                }
            })
        )

        # Pipeline artifacts
        source_output = pipeline.Artifact()
        build_output = pipeline.Artifact()

        # CodePipeline — source → build → deploy
        dvt_pipeline = pipeline.Pipeline(
            self, "DVTPipeline",
            pipeline_name="dvt-platform-pipeline",
            artifact_bucket=artifact_bucket,
            stages=[
                pipeline.StageProps(
                    stage_name="Source",
                    actions=[
                        actions.CodeCommitSourceAction(
                            action_name="Source",
                            repository=repo,
                            output=source_output,
                            branch="main"
                        )
                    ]
                ),
                pipeline.StageProps(
                    stage_name="Build",
                    actions=[
                        actions.CodeBuildAction(
                            action_name="CDKSynth",
                            project=build_project,
                            input=source_output,
                            outputs=[build_output]
                        )
                    ]
                )
            ]
        )

        # Outputs
        CfnOutput(
            self, "RepoUrl",
            value=repo.repository_clone_url_http,
            export_name="DVT-RepoUrl"
        )

        CfnOutput(
            self, "PipelineName",
            value=dvt_pipeline.pipeline_name,
            export_name="DVT-PipelineName"
        )
