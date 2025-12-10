#!/bin/bash

echo "🔄 Refreshing AWS credentials..."
gimme-aws-creds

echo "✅ Credentials refreshed. Now run:"
echo "export AWS_PROFILE=\"platform-dmd-nonprod-/DEVELOPER\""
echo "./run_app.sh"