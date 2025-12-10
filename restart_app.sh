#!/bin/bash

echo "🔄 Restarting DataClean AI..."

# Kill any existing streamlit processes
pkill -f streamlit

# Clear streamlit cache
rm -rf ~/.streamlit/cache 2>/dev/null

# Wait a moment
sleep 2

# Start fresh
echo "🚀 Starting fresh instance..."
streamlit run app.py