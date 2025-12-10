#!/usr/bin/env python3
"""
Test script for DataClean AI LLM functionality
Tests conversational agent and AI advisor components
"""
import pandas as pd
import numpy as np
from utils.conversational_agent import ConversationalAgent
from utils.ai_advisor import AIDataAdvisor

def create_test_data():
    """Create messy test dataset"""
    data = {
        'name': ['John Doe', 'jane smith', 'BOB JONES', None, 'alice brown', 'John Doe'],
        'email': ['john@email.com', 'invalid-email', 'bob@test.com', None, 'alice@domain.co', 'john@email.com'],
        'age': [25, '30', 'invalid', None, 28, 25],
        'salary': ['$50000', '60,000', 'N/A', '70000', '$55000', '$50000'],
        'date_joined': ['2023-01-15', '15/02/2023', None, '2023-03-20', '2023-01-15', '2023-01-15']
    }
    return pd.DataFrame(data)

def test_conversational_agent():
    """Test conversational agent with various commands"""
    print("🤖 Testing Conversational Agent...")
    print("=" * 50)
    
    agent = ConversationalAgent()
    df = create_test_data()
    
    print(f"Test Dataset: {len(df)} rows, {len(df.columns)} columns")
    print(f"Missing values: {df.isna().sum().sum()}")
    print(f"Duplicates: {df.duplicated().sum()}")
    print()
    
    # Test cases
    test_commands = [
        "clean_all",
        "find_issues", 
        "remove duplicates",
        "fix missing values",
        "analyze my data quality",
        "remove rows where age is missing",
        "standardize text formatting"
    ]
    
    for i, command in enumerate(test_commands, 1):
        print(f"Test {i}: '{command}'")
        print("-" * 30)
        
        try:
            response = agent.chat(command, df)
            
            print(f"✅ Status: {'Success' if response['success'] else 'Failed'}")
            print(f"📝 Message: {response['message']}")
            print(f"🔧 Actions: {response.get('actions', [])}")
            
            if response.get('is_fallback'):
                print("⚠️  Using fallback mode (AI unavailable)")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()

def test_ai_advisor():
    """Test AI data advisor"""
    print("🧠 Testing AI Data Advisor...")
    print("=" * 50)
    
    advisor = AIDataAdvisor()
    df = create_test_data()
    
    try:
        insights = advisor.analyze_dataset(df)
        
        print(f"✅ Analysis completed")
        print(f"📊 Quality Score: {insights.get('quality_score', 'N/A')}/100")
        print(f"🔍 Issues Found: {len(insights.get('issues', []))}")
        
        if insights.get('issues'):
            print("Issues:")
            for issue in insights['issues']:
                print(f"  - {issue}")
        
        print(f"💡 Recommendations: {len(insights.get('recommendations', []))}")
        if insights.get('recommendations'):
            for rec in insights['recommendations']:
                print(f"  - {rec}")
                
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()

def test_aws_connectivity():
    """Test AWS Bedrock connectivity"""
    print("☁️  Testing AWS Bedrock Connectivity...")
    print("=" * 50)
    
    try:
        import boto3
        
        # Test AWS credentials
        sts = boto3.client('sts')
        identity = sts.get_caller_identity()
        print(f"✅ AWS Credentials: Valid")
        print(f"📋 Account: {identity.get('Account', 'Unknown')}")
        print(f"👤 User: {identity.get('Arn', 'Unknown').split('/')[-1]}")
        
        # Test Bedrock access
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        print(f"✅ Bedrock Client: Connected")
        
        # Test model access (simple ping)
        agent = ConversationalAgent()
        if agent.is_available:
            print(f"✅ Model Access: Available")
            
            # Quick test
            response = agent.chat("Hello", None)
            if response['success']:
                print(f"✅ Model Response: Working")
            else:
                print(f"⚠️  Model Response: Issues detected")
        else:
            print(f"❌ Model Access: Unavailable")
            
    except Exception as e:
        print(f"❌ AWS Connection Error: {e}")
        print("💡 Tip: Run 'aws configure' or check your credentials")
    
    print()

def test_data_operations():
    """Test data cleaning operations"""
    print("🔧 Testing Data Operations...")
    print("=" * 50)
    
    from utils.cleaners import (
        remove_duplicates, fix_data_types, impute_missing_values,
        remove_outliers, standardize_text, intelligent_clean
    )
    
    df = create_test_data()
    print(f"Original: {len(df)} rows, {df.isna().sum().sum()} nulls")
    
    operations = [
        ("Remove Duplicates", remove_duplicates),
        ("Fix Data Types", fix_data_types),
        ("Impute Missing", impute_missing_values),
        ("Standardize Text", standardize_text),
        ("Intelligent Clean", intelligent_clean)
    ]
    
    for name, func in operations:
        try:
            df_test = df.copy()
            result_df, changes = func(df_test)
            print(f"✅ {name}: {changes} changes, {len(result_df)} rows")
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
    
    print()

def main():
    """Run all tests"""
    print("🚀 DataClean AI - LLM Test Suite")
    print("=" * 60)
    print()
    
    # Run tests
    test_aws_connectivity()
    test_conversational_agent()
    test_ai_advisor()
    test_data_operations()
    
    print("🎉 Test Suite Complete!")
    print()
    print("💡 Tips:")
    print("- If AWS tests fail, check your credentials with 'aws sts get-caller-identity'")
    print("- If models are unavailable, check Bedrock model access in AWS Console")
    print("- The app works in fallback mode even without AWS")

if __name__ == "__main__":
    main()