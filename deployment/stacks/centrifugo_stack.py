import aws_cdk.aws_ecs as ecs
import aws_cdk.aws_ecs_patterns as ecs_patterns
from aws_cdk import aws_ec2 as ec2
from aws_cdk import Duration
from aws_cdk import Stack
from aws_cdk.aws_certificatemanager import Certificate
from aws_cdk.aws_certificatemanager import CertificateValidation
from aws_cdk.aws_ecr_assets import Platform
from constructs import Construct


class CentrifugoStack(Stack):
    def create_webserver(self, props):

        image = ecs_patterns.ApplicationLoadBalancedTaskImageOptions(
            image=ecs.ContainerImage.from_asset(
                directory="../",
                file="socket.amd.dockerfile",
                exclude=["deployment", "app"],
                platform=Platform.LINUX_AMD64,
            )
        )

        ecs_cluster = ecs.Cluster(self, "ECS-Cent-Cluster", vpc=props["vpc"])

        ecs_cluster.add_capacity(
            "AutoScalingGroupCapacity",
            instance_type=ec2.InstanceType.of(ec2.InstanceClass.T2, ec2.InstanceSize.MEDIUM),
            min_capacity=1,
            max_capacity=3,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_ISOLATED),
        )

        cert_validation = CertificateValidation.from_dns(props["hosted_zone"])

        api_cert = Certificate(
            self,
            "delegat-centrifugo-cert",
            domain_name="socket.delegat.online",
            validation=cert_validation,
        )

        # ssl = SslPolicy()
        ecs_service = ecs_patterns.ApplicationLoadBalancedEc2Service(
            self,
            "Centrifugo",
            cluster=ecs_cluster,
            memory_reservation_mib=300,
            task_image_options=image,
            domain_name="socket.delegat.online",
            domain_zone=props["hosted_zone"],
            certificate=api_cert,
            open_listener=True,
            desired_count=1

        )

        ecs_service.target_group.configure_health_check(
            path="/health", interval=Duration.seconds(20), unhealthy_threshold_count=5
        )

        return ecs_service

    def __init__(self, scope: Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        webserver = self.create_webserver(props)

        self.output_props = props.copy()
        self.output_props["socket"] = webserver

    @property
    def outputs(self):
        return self.output_props
