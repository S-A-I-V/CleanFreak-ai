"""
Conversational AI agent for data transformations using AWS Bedrock.
Interprets natural language commands and translates them into data cleaning actions.
"""
import boto3
import json
import pandas as pd
import numpy as np
from botocore.exceptions import ClientError


class ConversationalAgent:
    """AI agent that understands natural language commands for data cleaning"""
    
    def __init__(self, region_name="us-east-1"):
        self.region_name = region_name
        self.client = None
        # Try Claude first (better for conversations), fallback to Titan
        self.model_id = "anthropic.claude-3-5-sonnet-20241022-v2:0"
        self.fallback_model = "anthropic.claude-3-haiku-20240307-v1:0"
        self.titan_model = "amazon.titan-text-express-v1"
        self.is_available = self._check_availability()
        self.conversation_history = []
    
    def _check_availability(self):
        """Check if Bedrock is available"""
        try:
            self.client = boto3.client("bedrock-runtime", region_name=self.region_name)
            return True
        except Exception:
            return False
    
    def chat(self, user_message, df=None, context=None):
        """
        Chat with the agent about data transformations
        
        Args:
            user_message: User's natural language request
            df: Current dataframe (optional)
            context: Additional context about the data
        
        Returns:
            dict with response, actions, and transformed data
        """
        if not self.is_available:
            return self._fallback_response(user_message)
        
        # Build context-aware prompt
        prompt = self._build_conversation_prompt(user_message, df, context)
        
        try:
            # Try Claude first
            response = self._invoke_claude(prompt)
            return self._parse_agent_response(response, df)
        except Exception as e:
            print(f"Claude failed: {e}, trying Titan...")
            try:
                response = self._invoke_titan(prompt)
                return self._parse_agent_response(response, df)
            except Exception as e2:
                print(f"Titan failed: {e2}")
                return self._fallback_response(user_message)
    
    def _build_conversation_prompt(self, user_message, df, context):
        """Build context-aware prompt for the agent"""
        prompt = f"""You are a data cleaning assistant. The user has uploaded a dataset and wants to clean it.

USER REQUEST: {user_message}
"""
        
        if df is not None:
            # Add dataset context
            prompt += f"""
CURRENT DATASET:
- Rows: {len(df)}
- Columns: {len(df.columns)}
- Column names: {', '.join(df.columns.tolist())}
- Missing values: {df.isna().sum().sum()} cells ({df.isna().sum().sum() / (len(df) * len(df.columns)) * 100:.1f}%)
- Duplicates: {df.duplicated().sum()} rows

SAMPLE DATA (first 3 rows):
{df.head(3).to_string()}
"""
        
        if context:
            prompt += f"\nADDITIONAL CONTEXT: {context}\n"
        
        prompt += """
RESPOND WITH:
1. A friendly explanation of what you'll do
2. Specific actions in this format:
   ACTIONS: [action1, action2, action3]
   
Available actions:
- remove_duplicates: Remove duplicate rows
- fix_data_types: Convert columns to correct types
- impute_missing: Fill missing values
- remove_outliers: Remove statistical outliers
- standardize_text: Normalize text formatting
- remove_empty: Remove empty rows
- filter_rows: Filter rows based on conditions
- rename_columns: Rename column names
- drop_columns: Remove specific columns

Example response:
"I'll help you clean this dataset! I notice you have 5 duplicate rows and some missing values in the email column. I'll remove the duplicates and fill in missing emails.

ACTIONS: remove_duplicates, impute_missing"

Now respond to the user's request:
"""
        
        return prompt
    
    def _invoke_claude(self, prompt):
        """Invoke Claude model"""
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1000,
            "temperature": 0.7,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        try:
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
        except ClientError:
            # Try fallback model
            response = self.client.invoke_model(
                modelId=self.fallback_model,
                body=json.dumps(request_body)
            )
        
        response_body = json.loads(response["body"].read())
        return response_body["content"][0]["text"]
    
    def _invoke_titan(self, prompt):
        """Invoke Titan model as fallback"""
        request_body = {
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": 1000,
                "temperature": 0.7,
            }
        }
        
        response = self.client.invoke_model(
            modelId=self.titan_model,
            body=json.dumps(request_body)
        )
        
        response_body = json.loads(response["body"].read())
        return response_body["results"][0]["outputText"]
    
    def _parse_agent_response(self, response, df):
        """Parse agent response and extract actions"""
        result = {
            "message": response,
            "actions": [],
            "success": True
        }
        
        # Extract actions from response
        if "ACTIONS:" in response:
            actions_line = response.split("ACTIONS:")[1].split("\n")[0]
            actions = [a.strip() for a in actions_line.split(",")]
            result["actions"] = actions
        
        # Clean up message (remove ACTIONS line)
        message = response.split("ACTIONS:")[0].strip()
        result["message"] = message
        
        return result
    
    def _fallback_response(self, user_message):
        """Fallback response when AI is unavailable"""
        # Simple keyword matching
        actions = []
        message = "I understand you want to clean your data. "
        
        keywords = user_message.lower()
        
        if "duplicate" in keywords:
            actions.append("remove_duplicates")
            message += "I'll remove duplicate rows. "
        
        if "missing" in keywords or "null" in keywords or "empty" in keywords:
            actions.append("impute_missing")
            message += "I'll fill missing values. "
        
        if "type" in keywords or "convert" in keywords:
            actions.append("fix_data_types")
            message += "I'll fix data types. "
        
        if "outlier" in keywords:
            actions.append("remove_outliers")
            message += "I'll remove outliers. "
        
        if "text" in keywords or "format" in keywords:
            actions.append("standardize_text")
            message += "I'll standardize text. "
        
        if not actions:
            # Default recommendation
            actions = ["remove_duplicates", "impute_missing", "fix_data_types"]
            message = "I'll perform standard cleaning: remove duplicates, fill missing values, and fix data types."
        
        return {
            "message": message,
            "actions": actions,
            "success": True,
            "is_fallback": True
        }
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
