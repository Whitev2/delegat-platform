import aws_cdk
import aws_cdk.aws_rds as rds
from aws_cdk import aws_memorydb
from aws_cdk import aws_ec2 as ec2
from aws_cdk import CfnOutput
from aws_cdk import Duration
from aws_cdk import Stack
from aws_cdk import Tags
from constructs import Construct

VPC_CIDR = "172.31.100.0/24"


class DbStack(Stack):
    def create_db(self, props):
        dbsg = ec2.SecurityGroup(
            self,
            "DatabaseSecurityGroup",
            vpc=props['vpc'],
            allow_all_outbound=True,
            security_group_name="Database_sg",
        )

        allAll = ec2.Port(protocol=ec2.Protocol("ALL"), string_representation="ALL")

        dbsg.add_ingress_rule(
            peer=ec2.Peer.ipv4("0.0.0.0/0"), connection=allAll, description="all from self"
        )
        dbsg.add_ingress_rule(
            peer=ec2.Peer.ipv4("0.0.0.0/0"), connection=ec2.Port.tcp(22), description="SSH"
        )

        dbsg.add_egress_rule(
            peer=ec2.Peer.ipv4("0.0.0.0/0"), connection=allAll, description="all out"
        )

        cred = rds.Credentials.from_generated_secret("delegatadmin")

        db = rds.DatabaseInstance(
            self,
            "Database",
            engine=rds.DatabaseInstanceEngine.postgres(version=rds.PostgresEngineVersion.VER_15_2),
            credentials=cred,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_ISOLATED),
            instance_type=ec2.InstanceType.of(ec2.InstanceClass.T4G, ec2.InstanceSize.MICRO),
            security_groups=[dbsg],
            vpc=props['vpc'],
            port=5432,
            multi_az=False,
            monitoring_interval=Duration.seconds(60),
            storage_type=rds.StorageType.GP2,
            allocated_storage=25,
        )

        Tags.of(db).add("Name", "PostgresDatabase", priority=300)

        return db

    def create_memory(self, props):
        sg_memorydb = ec2.SecurityGroup(self, 'MemoryDBServerSG',
                                        vpc=props['vpc'],
                                        allow_all_outbound=True,
                                        description='security group for redis',
                                        security_group_name='default-memorydb-server'
                                        )
        aws_cdk.Tags.of(sg_memorydb).add('Name', 'memorydb-server')

        sg_memorydb.add_ingress_rule(peer=ec2.Peer.ipv4("0.0.0.0/0"), connection=ec2.Port.tcp(6379),
                                     description='use-default-memorydb')
        sg_memorydb.add_ingress_rule(peer=sg_memorydb, connection=ec2.Port.all_tcp(),
                                     description='default-memorydb-server')

        acl = aws_memorydb.CfnACL(self, 'acl-conf', acl_name='acl-conf')

        subnet = aws_memorydb.CfnSubnetGroup(self)

        memorydb_cluster = aws_memorydb.CfnCluster(self, 'MemoryDBCluster',
                                                   acl_name=acl.acl_name,
                                                   cluster_name='my-memorydb-cluster',
                                                   auto_minor_version_upgrade=False,
                                                   engine_version='6.2',
                                                   node_type='db.t4g.micro',
                                                   subnet_group_name='default-memorydb-server',
                                                   num_replicas_per_shard=1,
                                                   num_shards=1,
                                                   security_group_ids=[sg_memorydb.security_group_id])

        memorydb_cluster.apply_removal_policy(policy=aws_cdk.RemovalPolicy.DESTROY,
                                              apply_to_update_replace_policy=False)

        return memorydb_cluster

    def __init__(self, scope: Construct, construct_id: str, props, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        db = self.create_db(props)

        #memory = self.create_memory(props)

        self.output_props = props.copy()
        self.output_props['db'] = db

        CfnOutput(
            self,
            "PostgresEndpoint",
            export_name="PostgresEndpoint",
            value=db.db_instance_endpoint_address,
        )

    @property
    def outputs(self):
        return self.output_props
