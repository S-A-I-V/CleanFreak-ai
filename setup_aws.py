#!/usr/bin/env python3
"""
AWS Setup Helper for DataClean AI
Helps configure AWS credentials and verify Bedrock access
"""
import os
import subprocess
import sys

def check_aws_cli():
    """Check if AWS CLI is installed"""
    try:
        result = subprocess.run(['aws', '--version'], capture_output=True, text=True)
        print(f"✅ AWS CLI installed: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("❌ AWS CLI not found. Install it with:")
        print("   pip install awscli")
        return False

def check_credentials():
    """Check if AWS credentials are configured"""
    try:
        result = subprocess.run(['aws', 'sts', 'get-caller-identity'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ AWS credentials configured")
            print(f"   Account: {result.stdout}")
            return True
        else:
            print("❌ AWS credentials not configured")
            print(f"   Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error checking credentials: {e}")
        return False

def setup_credentials():
    """Guide user through credential setup"""
    print("\n🔧 Setting up AWS credentials...")
    print("You need:")
    print("1. AWS Access Key ID")
    print("2. AWS Secret Access Key")
    print("3. Default region (recommend: us-east-1)")
    print("\nRun: aws configure")
    print("Or set environment variables:")
    print("export AWS_ACCESS_KEY_ID=your_key")
    print("export AWS_SECRET_ACCESS_KEY=your_secret")
    print("export AWS_DEFAULT_REGION=us-east-1")

def check_bedrock_region():
    """Check if current region supports Bedrock"""
    try:
        result = subprocess.run(['aws', 'configure', 'get', 'region'], capture_output=True, text=True)
        region = result.stdout.strip()
        
        bedrock_regions = ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
        if region in bedrock_regions:
            print(f"✅ Region {region} supports Bedrock")
            return True
        else:
            print(f"⚠️  Region {region} may not support all Bedrock models")
            print("   Recommended: us-east-1")
            return False
    except:
        print("❌ Could not determine AWS region")
        return False

def test_bedrock_access():
    """Test Bedrock model access"""
    try:
        import boto3
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        # Try to list models (this will fail if no access)
        bedrock_client = boto3.client('bedrock', region_name='us-east-1')
        response = bedrock_client.list_foundation_models()
        
        print("✅ Bedrock access confirmed")
        print(f"   Available models: {len(response.get('modelSummaries', []))}")
        return True
        
    except Exception as e:
        print(f"❌ Bedrock access failed: {e}")
        print("   Check model access in AWS Console → Bedrock → Model access")
        return False

def main():
    print("🚀 DataClean AI - AWS Setup Helper\n")
    
    # Check AWS CLI
    if not check_aws_cli():
        return
    
    # Check credentials
    if not check_credentials():
        setup_credentials()
        return
    
    # Check region
    check_bedrock_region()
    
    # Test Bedrock
    print("\n🧪 Testing Bedrock access...")
    if test_bedrock_access():
        print("\n🎉 Setup complete! AI features should work now.")
    else:
        print("\n⚠️  AI features may not work. Check Bedrock model access.")
    
    print("\n💡 If AI still doesn't work, the app will use fallback mode.")
    print("   All cleaning features work without AI!")

if __name__ == "__main__":
    main()