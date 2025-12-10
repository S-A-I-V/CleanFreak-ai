"""
AI-powered data quality advisor using AWS Bedrock.
Analyzes datasets and provides intelligent recommendations for cleaning operations with quality scoring.
"""
import boto3
import json
import pandas as pd
import numpy as np
from botocore.exceptions import ClientError, NoCredentialsError


class AIDataAdvisor:
    """AI advisor for data quality analysis and recommendations"""
    
    def __init__(self, region_name="us-east-1"):
        self.region_name = region_name
        self.client = None
        self.model_id = "amazon.titan-text-express-v1"
        self.is_available = self._check_availability()
    
    def _check_availability(self):
        """Check if Bedrock is available and accessible"""
        try:
            self.client = boto3.client("bedrock-runtime", region_name=self.region_name)
            return True
        except (NoCredentialsError, Exception):
            return False
    
    def analyze_dataset(self, df, sample_size=100):
        """
        Analyze dataset and provide AI-powered recommendations
        
        Args:
            df: pandas DataFrame to analyze
            sample_size: number of rows to sample for analysis
        
        Returns:
            dict with recommendations, insights, and suggested operations
        """
        if not self.is_available:
            return self._fallback_analysis(df)
        
        # Generate dataset summary
        summary = self._generate_dataset_summary(df, sample_size)
        
        # Create prompt for AI
        prompt = self._create_analysis_prompt(summary)
        
        # Get AI recommendations
        try:
            ai_response = self._invoke_bedrock(prompt)
            return self._parse_ai_response(ai_response, summary)
        except Exception as e:
            print(f"AI analysis failed: {e}")
            return self._fallback_analysis(df)
    
    def _generate_dataset_summary(self, df, sample_size):
        """Generate comprehensive dataset summary"""
        sample_df = df.head(min(sample_size, len(df)))
        
        summary = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": []
        }
        
        for col in df.columns:
            col_info = {
                "name": col,
                "dtype": str(df[col].dtype),
                "null_count": int(df[col].isna().sum()),
                "null_percentage": round(df[col].isna().sum() / len(df) * 100, 2),
                "unique_count": int(df[col].nunique()),
                "sample_values": []
            }
            
            # Get sample non-null values
            non_null_values = sample_df[col].dropna()
            if len(non_null_values) > 0:
                sample_values = non_null_values.head(5).tolist()
                col_info["sample_values"] = [str(v)[:50] for v in sample_values]
            
            # Add statistics for numeric columns
            if df[col].dtype in ['int64', 'float64']:
                col_info["min"] = float(df[col].min()) if pd.notna(df[col].min()) else None
                col_info["max"] = float(df[col].max()) if pd.notna(df[col].max()) else None
                col_info["mean"] = float(df[col].mean()) if pd.notna(df[col].mean()) else None
            
            summary["columns"].append(col_info)
        
        # Calculate overall quality metrics
        total_cells = len(df) * len(df.columns)
        null_cells = df.isna().sum().sum()
        summary["overall_null_percentage"] = round(null_cells / total_cells * 100, 2)
        summary["duplicate_rows"] = int(df.duplicated().sum())
        
        return summary
    
    def _create_analysis_prompt(self, summary):
        """Create structured prompt for AI analysis"""
        prompt = f"""Analyze this dataset and provide data quality recommendations.

Dataset has {summary['total_rows']} rows and {summary['total_columns']} columns.
Missing data: {summary['overall_null_percentage']}%
Duplicate rows: {summary['duplicate_rows']}

Columns:
"""
        
        for col in summary['columns'][:10]:  # Limit to first 10 columns
            prompt += f"\n- {col['name']}: {col['dtype']}, {col['null_percentage']}% missing"
            if col['sample_values']:
                prompt += f", samples: {', '.join(col['sample_values'][:3])}"
        
        prompt += """

Provide a data quality score from 0-100, list the top 3 issues, recommend cleaning operations (choose from: remove_duplicates, fix_data_types, impute_missing, remove_outliers, standardize_text, remove_empty), and explain why.

Response format:
SCORE: 85
ISSUES: High missing data in email column, Date format inconsistencies, Duplicate records detected
OPERATIONS: remove_duplicates, impute_missing, fix_data_types
EXPLANATION: The dataset has good overall quality but needs duplicate removal and missing value imputation. Email validation and date standardization will improve data consistency.
"""
        
        return prompt
    
    def _invoke_bedrock(self, prompt):
        """Invoke AWS Bedrock model"""
        native_request = {
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": 512,
                "temperature": 0.3,  # Lower temperature for more focused responses
                "topP": 0.9,
            },
        }
        
        response = self.client.invoke_model(
            modelId=self.model_id,
            body=json.dumps(native_request)
        )
        
        model_response = json.loads(response["body"].read())
        return model_response["results"][0]["outputText"]
    
    def _parse_ai_response(self, ai_response, summary):
        """Parse AI response into structured format"""
        result = {
            "quality_score": 70,  # Default
            "issues": [],
            "recommended_operations": [],
            "explanation": ai_response,
            "raw_response": ai_response
        }
        
        # Parse structured response
        lines = ai_response.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('SCORE:'):
                try:
                    score_text = line.replace('SCORE:', '').strip()
                    result["quality_score"] = int(''.join(filter(str.isdigit, score_text)))
                except:
                    pass
            elif line.startswith('ISSUES:'):
                issues_text = line.replace('ISSUES:', '').strip()
                result["issues"] = [i.strip() for i in issues_text.split(',')]
            elif line.startswith('OPERATIONS:'):
                ops_text = line.replace('OPERATIONS:', '').strip()
                result["recommended_operations"] = [o.strip() for o in ops_text.split(',')]
            elif line.startswith('EXPLANATION:'):
                result["explanation"] = line.replace('EXPLANATION:', '').strip()
        
        return result
    
    def _fallback_analysis(self, df):
        """Fallback analysis when AI is not available"""
        total_cells = len(df) * len(df.columns)
        null_cells = df.isna().sum().sum()
        null_percentage = (null_cells / total_cells * 100) if total_cells > 0 else 0
        duplicate_count = df.duplicated().sum()
        
        # Calculate quality score
        quality_score = 100
        quality_score -= min(null_percentage, 30)  # Penalize up to 30 points for nulls
        quality_score -= min(duplicate_count / len(df) * 50, 20)  # Penalize up to 20 for duplicates
        quality_score = max(0, int(quality_score))
        
        # Determine issues
        issues = []
        if null_percentage > 10:
            issues.append(f"High missing data ({null_percentage:.1f}%)")
        if duplicate_count > 0:
            issues.append(f"{duplicate_count} duplicate rows found")
        
        # Count columns with potential type issues
        type_issues = sum(1 for col in df.columns if df[col].dtype == 'object')
        if type_issues > 0:
            issues.append(f"{type_issues} columns may need type conversion")
        
        # Recommend operations
        recommended_ops = []
        if duplicate_count > 0:
            recommended_ops.append("remove_duplicates")
        if null_percentage > 5:
            recommended_ops.append("impute_missing")
        if type_issues > 0:
            recommended_ops.append("fix_data_types")
        
        return {
            "quality_score": quality_score,
            "issues": issues[:3],
            "recommended_operations": recommended_ops[:3],
            "explanation": f"Rule-based analysis: Dataset has {null_percentage:.1f}% missing data and {duplicate_count} duplicates. Quality score: {quality_score}/100.",
            "is_fallback": True
        }
