import aws_cdk.aws_ecs as ecs
import aws_cdk.aws_ecs_patterns as ecs_patterns
from aws_cdk import aws_ec2 as ec2
from aws_cdk import Stack
from aws_cdk.aws_certificatemanager import Certificate
from aws_cdk.aws_certificatemanager import CertificateValidation
from aws_cdk.aws_ecr_assets import Platform
from constructs import Construct

VPC_CIDR = "172.31.100.0/24"


class AppStack(Stack):

    def create_webserver(self, props):
        image = ecs_patterns.ApplicationLoadBalancedTaskImageOptions(
            image=ecs.ContainerImage.from_asset(
                directory="../",
                file="api.dockerfile",
                exclude=["deployment", "centrifugo_app"],
                platform=Platform.LINUX_AMD64,
            )
        )

        ecs_cluster = ecs.Cluster(self, "ECS-Cluster", vpc=props["vpc"])

        cert_validation = CertificateValidation.from_dns(props["hosted_zone"])

        ecs_cluster.add_capacity(
            "AutoScalingGroupCapacity",
            instance_type=ec2.InstanceType.of(ec2.InstanceClass.T2, ec2.InstanceSize.MEDIUM),
            min_capacity=2,
            max_capacity=3,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_ISOLATED),
        )

        api_cert = Certificate(
            self,
            "delegat-api-cert",
            domain_name="api.delegat.online",
            validation=cert_validation,
        )

        ecs_service = ecs_patterns.ApplicationLoadBalancedEc2Service(
            self,
            "FastAPI",
            cluster=ecs_cluster,
            memory_reservation_mib=350,
            task_image_options=image,
            domain_name="api.delegat.online",
            domain_zone=props["hosted_zone"],
            certificate=api_cert,
            open_listener=True,
            desired_count=2
        )

        return ecs_service

    def __init__(self, scope: Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        webserver = self.create_webserver(props)

        self.output_props = props.copy()
        self.output_props['webserver'] = webserver

    @property
    def outputs(self):
        return self.output_props
