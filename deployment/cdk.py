import os

import aws_cdk as cdk
from aws_cdk import App
from stacks import app_stack, bucket_stack, db_stack, network_stack, centrifugo_stack


app = App()

region = "us-east-1"
env = cdk.Environment(account=os.getenv("AWS_ID"), region=region)

props = {}


ns = network_stack.NetworkStack(
    app,
    "NetworkStack",
    env=env, props=props
)

dbs = db_stack.DbStack(
    app,
    "DBStack",
    env=env, props=ns.outputs
)
dbs.add_dependency(ns)

bs = bucket_stack.BucketStack(
    app,
    "BucketStack",
    env=env, props=ns.outputs
)
bs.add_dependency(ns)

api = app_stack.AppStack(
    app,
    "AppStack",
    env=env, props=ns.outputs
)

socket = centrifugo_stack.CentrifugoStack(
    app,
    "CentrifugoStack",
    env=env, props=ns.outputs
)


app.synth()
