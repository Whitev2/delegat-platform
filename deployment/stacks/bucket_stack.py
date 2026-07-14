
from aws_cdk import aws_cloudfront as cloudfront
from aws_cdk import aws_iam as iam
from aws_cdk import aws_route53
from aws_cdk import aws_route53_targets as targets
from aws_cdk import aws_s3 as s3
from aws_cdk import CfnOutput
from aws_cdk import RemovalPolicy
from aws_cdk import Stack
from aws_cdk import aws_ec2 as ec2
from aws_cdk.aws_certificatemanager import Certificate
from aws_cdk.aws_certificatemanager import CertificateValidation
from aws_cdk.aws_cloudfront import Behavior
from aws_cdk.aws_cloudfront import SourceConfiguration
from constructs import Construct

VPC_CIDR = "172.31.100.0/24"


class BucketStack(Stack):

    def create_bucket(self, props):
        bucket = s3.Bucket(
            self,
            "bucket",
            bucket_name="delegat-bucket",
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY
        )

        oai = cloudfront.OriginAccessIdentity(self, "delegat-oai")

        #endpoint = ec2.GatewayVpcEndpoint()

        bucket_policy = iam.PolicyStatement(
            actions=["s3:GetObject"],
            resources=[bucket.arn_for_objects("*")],
            principals=[
                iam.CanonicalUserPrincipal(
                    oai.cloud_front_origin_access_identity_s3_canonical_user_id
                )
            ],
        )

        bucket.add_to_resource_policy(bucket_policy)

        origin_source_config = cloudfront.S3OriginConfig(
            s3_bucket_source=bucket, origin_access_identity=oai
        )

        behavior = Behavior(is_default_behavior=True)
        sc = SourceConfiguration(behaviors=[behavior], s3_origin_source=origin_source_config)

        cert_validation = CertificateValidation.from_dns(props['hosted_zone'])

        static_cert = Certificate(
            self,
            "delegat-static-cert",
            domain_name="static.delegat.online",
            validation=cert_validation,
        )

        distribution = cloudfront.CloudFrontWebDistribution(
            self,
            "cloudfront_distribution",
            origin_configs=[sc],
            viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
            viewer_certificate=cloudfront.ViewerCertificate.from_acm_certificate(
                certificate=static_cert, aliases=["static.delegat.online"]
            )
        )

        aws_route53.ARecord(
            self,
            "static-alias-record",
            zone=props['hosted_zone'],
            record_name="static.delegat.online",
            target=aws_route53.RecordTarget.from_alias(targets.CloudFrontTarget(distribution)),
        )

        return bucket, distribution

    def __init__(self, scope: Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        bucket, distribution = self.create_bucket(props)

        self.output_props = props.copy()
        self.output_props['bucket'] = bucket
        self.output_props['distribution'] = distribution

        CfnOutput(
            self,
            "BucketUrl",
            export_name="BucketUrl",
            value='https://static.delegat.online',
        )

    @property
    def outputs(self):
        return self.output_props
