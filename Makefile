# usage: make deploy stage=dev
## SSO start URL: https://delegat-dev.awsapps.com/start

database_version="0.0.3"

stage=dev

profile=dg-$(stage)

sso:
	aws sso login --profile $(profile)

sso-configure:
	aws configure sso --profile $(profile)


deploy:
	cd deployment && cdk deploy --profile $(profile)

destroy:
	cd deployment && cdk destroy --profile $(profile)

migrate:
	alembic revision --autogenerate -m ${database_version}

upgrade:
	alembic upgrade head
