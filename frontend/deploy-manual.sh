#!/bin/bash
set -e

echo "🚀 Manual Frontend Deployment for AWS Academy"
echo ""

# Build the frontend
echo "📦 Building frontend..."
pnpm install --silent
pnpm build

# Check if bucket exists, if not create it
BUCKET_NAME="order-management-frontend-${AWS_ACCOUNT_ID:-$(aws sts get-caller-identity --query Account --output text)}"
echo ""
echo "🪣 Checking S3 bucket: $BUCKET_NAME"

if aws s3 ls "s3://$BUCKET_NAME" 2>&1 | grep -q 'NoSuchBucket'
then
    echo "Creating bucket..."
    aws s3 mb s3://$BUCKET_NAME --region us-east-1
    
    # Configure bucket for static website hosting
    aws s3 website s3://$BUCKET_NAME \
        --index-document index.html \
        --error-document index.html
    
    # Make bucket public
    aws s3api put-public-access-block \
        --bucket $BUCKET_NAME \
        --public-access-block-configuration \
        "BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false"
    
    # Add bucket policy
    cat > /tmp/bucket-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::$BUCKET_NAME/*"
    }
  ]
}
EOF
    
    aws s3api put-bucket-policy \
        --bucket $BUCKET_NAME \
        --policy file:///tmp/bucket-policy.json
    
    rm /tmp/bucket-policy.json
else
    echo "Bucket already exists"
fi

# Upload files
echo ""
echo "📤 Uploading files to S3..."
aws s3 sync dist/ s3://$BUCKET_NAME/ --delete

echo ""
echo "✅ Frontend deployed successfully!"
echo ""
echo "🌐 URL: http://$BUCKET_NAME.s3-website-us-east-1.amazonaws.com"
echo ""
