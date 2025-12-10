#!/bin/bash

# DataClean AI - Run Script with AWS Profile
echo "🚀 Starting DataClean AI..."

# Check if AWS profile is set
if [ -z "$AWS_PROFILE" ]; then
    echo "⚠️  AWS_PROFILE not set. Available profiles:"
    grep -E "^\[" ~/.aws/credentials | sed 's/\[//g' | sed 's/\]//g'
    echo ""
    echo "Set profile with: export AWS_PROFILE=your-profile-name"
    echo "Or run without AI features (app still works!)"
    echo ""
fi

# Check AWS credentials
echo "🔍 Checking AWS setup..."
aws sts get-caller-identity 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ AWS credentials working"
else
    echo "⚠️  AWS credentials not working - app will use fallback mode"
    echo "💡 All cleaning features work without AWS!"
fi

echo ""
echo "🌟 Starting Streamlit app..."
echo "📱 App will open at: http://localhost:8501"
echo ""

# Run the app
streamlit run app.py