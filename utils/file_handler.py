"""
File upload and download utilities.
Handles CSV/Excel file loading with error handling and generates downloadable cleaned data files.
"""
import pandas as pd
import streamlit as st
from io import BytesIO
from datetime import datetime
from config.settings import CLEANING_OPERATIONS, FILE_NAMING


def load_file(uploaded_file):
    """Load CSV or Excel file and handle edge cases"""
    try:
        # Read file
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        # Handle empty files
        if df.empty:
            st.error("The uploaded file is empty!")
            return None
        
        # Handle files with no headers
        if df.columns.tolist() == list(range(len(df.columns))):
            st.warning("No headers detected. Using default column names.")
            df.columns = [f"Column_{i+1}" for i in range(len(df.columns))]
        
        return df
    
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        st.info("Please ensure your file is properly formatted and try again.")
        return None


def create_download_link(df):
    """Create downloadable CSV from dataframe"""
    csv_buffer = BytesIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)
    return csv_buffer


def generate_filename(original_filename, selected_operations):
    """Generate meaningful filename for cleaned data"""
    # Remove extension from original filename
    base_name = original_filename.rsplit('.', 1)[0]
    
    # Add timestamp
    timestamp = datetime.now().strftime(FILE_NAMING["timestamp_format"])
    
    # Add operation names if configured
    if FILE_NAMING["include_operations"] and selected_operations:
        # Get short names for operations
        operation_names = []
        for op_key in selected_operations:
            if op_key in CLEANING_OPERATIONS:
                # Create short name (e.g., "remove_duplicates" -> "dedup")
                short_names = {
                    "remove_duplicates": "dedup",
                    "fix_data_types": "types",
                    "impute_missing": "impute",
                    "remove_outliers": "outliers",
                    "standardize_text": "stdtext",
                    "remove_empty": "noempty"
                }
                operation_names.append(short_names.get(op_key, op_key[:5]))
        
        operations_str = "_".join(operation_names)
        filename = f"{base_name}_{FILE_NAMING['prefix']}_{operations_str}_{timestamp}.csv"
    else:
        filename = f"{base_name}_{FILE_NAMING['prefix']}_{timestamp}.csv"
    
    return filename
