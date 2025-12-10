#!/usr/bin/env python3
"""
AWS Credentials Refresh Script
Run this inside your virtual environment to refresh AWS credentials
"""
import subprocess
import sys
import os

def refresh_aws_credentials():
    """Refresh AWS credentials using gimme-aws-creds"""
    print("🔄 Refreshing AWS Credentials...")
    
    try:
        # Try to run gimme-aws-creds directly
        result = subprocess.run(['gimme-aws-creds'], 
                              capture_output=False, 
                              text=True)
        
        if result.returncode == 0:
            print("✅ Credentials refreshed successfully!")
            return True
        else:
            print("❌ Failed to refresh credentials")
            return False
            
    except FileNotFoundError:
        print("❌ gimme-aws-creds not found")
        print("💡 Install it with: pip install gimme-aws-creds")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_aws_status():
    """Check current AWS status"""
    print("\n🔍 Checking AWS Status...")
    
    try:
        result = subprocess.run(['aws', 'sts', 'get-caller-identity'], 
                              capture_output=True, 
                              text=True)
        
        if result.returncode == 0:
            print("✅ AWS credentials are working")
            print(result.stdout)
        else:
            print("❌ AWS credentials not working")
            print(result.stderr)
            
    except FileNotFoundError:
        print("❌ AWS CLI not found")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    print("🚀 AWS Credentials Refresh Tool")
    print("=" * 40)
    
    # Check current status
    check_aws_status()
    
    # Try to refresh
    if refresh_aws_credentials():
        # Check status again
        check_aws_status()
        print("\n🎉 Ready to use AI features!")
    else:
        print("\n⚠️  Using fallback mode (app still works!)")
        print("\n💡 Manual steps:")
        print("1. Exit venv: deactivate")
        print("2. Run: gimme-aws-creds")
        print("3. Re-enter venv: source venv/bin/activate")
        print("4. Set profile: export AWS_PROFILE='your-profile'")

if __name__ == "__main__":
    main()