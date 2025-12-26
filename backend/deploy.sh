#!/bin/bash
set -e

echo "Preparing dependencies..."
poetry install --only main

# Generate requirements.txt from Poetry lockfile
poetry run pip freeze > requirements.txt

echo "Building Lambda function..."
sam build

echo ""
echo "Deploying to AWS..."
sam deploy --guided

echo ""
echo "Backend deployed!"

# Get the actual stack name from samconfig.toml
STACK_NAME=$(grep 'stack_name' samconfig.toml 2>/dev/null | cut -d'"' -f2 || echo "orders-back")

aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs' \
  --output table
