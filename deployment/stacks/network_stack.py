from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_route53
from aws_cdk import Stack
from constructs import Construct

VPC_CIDR = "172.31.100.0/24"


class NetworkStack(Stack):
    def create_VPC(self):
        vpc = ec2.Vpc(
            self,
            "Vpc",
            ip_addresses=ec2.IpAddresses.cidr(VPC_CIDR),
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public-Subent",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=26,
                ),
                ec2.SubnetConfiguration(
                    name="Private-Subent",
                    subnet_type=ec2.SubnetType.PRIVATE_ISOLATED,
                    cidr_mask=26,
                ),
            ],
            max_azs=2,
            gateway_endpoints={
                "S3": ec2.GatewayVpcEndpointOptions(
                    service=ec2.GatewayVpcEndpointAwsService.S3
                )
            }
        )
        return vpc

    def create_nat_instance(self, vpc):
        amzn_linux = ec2.MachineImage.latest_amazon_linux(
            generation=ec2.AmazonLinuxGeneration.AMAZON_LINUX_2
        )
        user_data = self.get_user_data("nat_instance")
        nat = ec2.Instance(
            self,
            "NATInstanceInLZ",
            vpc=vpc,
            security_group=self.create_nat_sg(vpc),
            instance_type=ec2.InstanceType.of(ec2.InstanceClass.T2, ec2.InstanceSize.NANO),
            machine_image=amzn_linux,
            user_data=ec2.UserData.custom(user_data),
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PUBLIC),
            source_dest_check=False,
        )
        return nat

    def add_route_to_nat(self, vpc, nat_instance):
        # select the private subnet created before
        private_subnet = vpc.isolated_subnets

        # add the default route pointing to the nat instance
        private_subnet[0].add_route(
            "DefRouteToNAT",
            router_id=nat_instance.instance_id,
            router_type=ec2.RouterType.INSTANCE,
            destination_cidr_block="0.0.0.0/0",
            enables_internet_connectivity=True,
        )

    def create_nat_sg(self, vpc):
        sg = ec2.SecurityGroup(
            self,
            id="NatInstanceSG",
            vpc=vpc,
            allow_all_outbound=False,
            description="Nat Instance Security Group",
        )
        sg.add_ingress_rule(
            peer=ec2.Peer.ipv4(VPC_CIDR),
            connection=ec2.Port.tcp(80),
            description="HTTP ingress",
        )
        sg.add_ingress_rule(
            peer=ec2.Peer.ipv4(VPC_CIDR),
            connection=ec2.Port.tcp(465),
            description="MAIL ingress",
        )
        sg.add_ingress_rule(
            peer=ec2.Peer.ipv4(VPC_CIDR),
            connection=ec2.Port.tcp(443),
            description="HTTPS ingress",
        )
        sg.add_egress_rule(
            peer=ec2.Peer.ipv4("0.0.0.0/0"),
            connection=ec2.Port.tcp(80),
            description="HTTP egress",
        )
        sg.add_egress_rule(
            peer=ec2.Peer.ipv4("0.0.0.0/0"),
            connection=ec2.Port.tcp(465),
            description="MAIL egress",
        )
        sg.add_egress_rule(
            peer=ec2.Peer.ipv4("0.0.0.0/0"),
            connection=ec2.Port.tcp(443),
            description="HTTPS egress",
        )
        return sg

    def create_hosted_zone(self):
        return aws_route53.HostedZone.from_lookup(
            self, "hosted_zone", domain_name="delegat.online"
        )

    def get_user_data(self, filename):
        with open("./user_data/" + filename) as f:
            user_data = f.read()
        return user_data

    def __init__(self, scope: Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        vpc = self.create_VPC()

        # create NAT instance
        nat_instance = self.create_nat_instance(vpc)
        self.add_route_to_nat(vpc, nat_instance)

        self.output_props = props.copy()
        self.output_props['vpc'] = vpc
        self.output_props['public_subnets'] = vpc.public_subnets
        self.output_props['private_subnets'] = vpc.isolated_subnets

        hosted_zone = self.create_hosted_zone()

        self.output_props['hosted_zone'] = hosted_zone


    @property
    def outputs(self):
        return self.output_props
