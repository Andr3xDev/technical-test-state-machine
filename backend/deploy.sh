#!/bin/bash
set -e

# Define S3 bucket name
S3_BUCKET="order-services-deployments"
REGION="us-east-1"

# Create S3 bucket if it doesn't exist
echo "Checking S3 bucket..."
if ! aws s3 ls "s3://$S3_BUCKET" 2>&1 > /dev/null; then
    echo "Creating S3 bucket: $S3_BUCKET"
    aws s3 mb "s3://$S3_BUCKET" --region $REGION
fi

echo ""
echo "Preparing dependencies..."
poetry install --only main

# Generate requirements.txt from Poetry lockfile
poetry run pip freeze > requirements.txt

echo "Building Lambda function..."
sam build

echo ""
echo "Deploying to AWS..."
sam deploy

echo ""
echo "Backend deployed!"

# Get the actual stack name from samconfig.toml
STACK_NAME=$(grep 'stack_name' samconfig.toml 2>/dev/null | cut -d'"' -f2 || echo "orders-back")

aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs' \
  --output table
