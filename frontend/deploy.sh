#!/bin/bash
set -e

# Load environment variables from root .env
if [ -f "../.env" ]; then
    export $(grep -v '^#' ../.env | xargs)
fi

pnpm install --silent
pnpm build

aws cloudformation deploy \
  --template-file template.yaml \
  --stack-name order-management-frontend

BUCKET=$(aws cloudformation describe-stacks --stack-name order-management-frontend \
  --query 'Stacks[0].Outputs[?OutputKey==`FrontendBucketName`].OutputValue' --output text)

aws s3 sync dist/ s3://$BUCKET/ --delete --quiet

echo ""
echo "Frontend deployed!"
aws cloudformation describe-stacks --stack-name order-management-frontend \
  --query 'Stacks[0].Outputs[?OutputKey==`FrontendUrl`].[OutputValue]' --output text
