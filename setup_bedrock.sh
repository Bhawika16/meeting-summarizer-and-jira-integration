#!/bin/bash

# AWS Bedrock Meeting Summarizer Setup
echo "🎤 Setting up AWS Bedrock Meeting Transcript Summarizer"
echo "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" 

# Install AWS-specific requirements
echo "📦 Installing AWS Bedrock dependencies..."
python3 -m pip install -r requirements_bedrock.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Check if AWS CLI is installed
if command -v aws &> /dev/null; then
    echo "✅ AWS CLI found"
    aws --version
else
    echo "⚠️  AWS CLI not found. Installing..."
    # Install AWS CLI for macOS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
        sudo installer -pkg AWSCLIV2.pkg -target /
        rm AWSCLIV2.pkg
    else
        echo "Please install AWS CLI manually: https://aws.amazon.com/cli/"
    fi
fi

echo ""
echo "🔧 AWS Configuration Setup"
echo ""

# Check for existing AWS credentials
if [ -f ~/.aws/credentials ] || [ -f ~/.aws/config ]; then
    echo "✅ AWS configuration files found"
    
    # Test AWS access
    echo "🔍 Testing AWS access..."
    aws sts get-caller-identity --output table 2>/dev/null
    
    if [ $? -eq 0 ]; then
        echo "✅ AWS credentials are working"
    else
        echo "⚠️  AWS credentials may need updating"
    fi
else
    echo "⚠️  No AWS configuration found"
fi

echo ""
echo "🎯 AWS Bedrock Setup Options:"
echo ""
echo "1. 📋 For SSO (Data Science Role):"
echo "   aws configure sso"
echo "   aws sso login --profile your-data-science-profile"
echo "   export AWS_PROFILE=your-data-science-profile"
echo ""
echo "2. 🔑 For Access Keys:"
echo "   aws configure"
echo "   # Enter your access key and secret"
echo ""
echo "3. 🌎 Set Default Region:"
echo "   export AWS_DEFAULT_REGION=us-east-1"
echo ""

# Create directories
echo "📁 Creating output directories..."
mkdir -p output
mkdir -p batch_output

echo "✅ Setup completed!"
echo ""
echo "🧪 Test the setup with:"
echo "   python3 bedrock_cli.py setup-aws"
echo "   python3 bedrock_cli.py test-connection"
echo ""
echo "📋 Quick Start:"
echo "   python3 bedrock_cli.py sample"
echo "   python3 bedrock_cli.py analyze sample_meeting_transcript.txt"