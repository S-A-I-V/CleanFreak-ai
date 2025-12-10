"""
Data cleaning operations - Robust for ugliest data.
Provides intelligent cleaning functions including duplicate removal, type fixing, imputation, outlier removal, and text standardization.
"""
import pandas as pd
import numpy as np
from utils.validators import (
    validate_email, parse_date_smart, clean_price, 
    clean_phone, clean_text, clean_numeric
)


def intelligent_clean(df):
    """Smart cleaning based on column headers - handles ugliest data"""
    corrections = 0
    
    for col in df.columns:
        col_lower = col.lower()
        
        # Email validation
        if 'email' in col_lower or 'mail' in col_lower:
            before_nulls = df[col].isna().sum()
            df[col] = df[col].apply(validate_email)
            after_nulls = df[col].isna().sum()
            corrections += (after_nulls - before_nulls)
        
        # Phone number cleaning
        elif 'phone' in col_lower or 'mobile' in col_lower or 'tel' in col_lower:
            before_nulls = df[col].isna().sum()
            df[col] = df[col].apply(clean_phone)
            after_nulls = df[col].isna().sum()
            corrections += (after_nulls - before_nulls)
        
        # Date parsing
        elif any(keyword in col_lower for keyword in ['date', 'time', 'dob', 'birth', 'created', 'updated', 'timestamp']):
            before_nulls = df[col].isna().sum()
            df[col] = df[col].apply(parse_date_smart)
            after_nulls = df[col].isna().sum()
            corrections += (after_nulls - before_nulls)
        
        # Price/cost cleaning
        elif any(keyword in col_lower for keyword in ['price', 'cost', 'amount', 'salary', 'revenue', 'payment', 'fee', 'charge', 'total']):
            before_nulls = df[col].isna().sum()
            df[col] = df[col].apply(clean_price)
            after_nulls = df[col].isna().sum()
            corrections += (after_nulls - before_nulls)
        
        # Numeric cleaning (for columns with numeric-like names)
        elif any(keyword in col_lower for keyword in ['age', 'count', 'quantity', 'qty', 'number', 'num', 'id']):
            if df[col].dtype == 'object':
                before_nulls = df[col].isna().sum()
                df[col] = df[col].apply(clean_numeric)
                after_nulls = df[col].isna().sum()
                corrections += (after_nulls - before_nulls)
        
        # Text cleaning (for obvious text columns)
        elif any(keyword in col_lower for keyword in ['name', 'description', 'comment', 'note', 'address', 'city', 'country']):
            before_nulls = df[col].isna().sum()
            df[col] = df[col].apply(clean_text)
            after_nulls = df[col].isna().sum()
            corrections += (after_nulls - before_nulls)
    
    return df, corrections


def remove_duplicates(df):
    """Remove duplicate rows"""
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    # Reset index to avoid non-unique index issues
    df = df.reset_index(drop=True)
    return df, removed


def fix_data_types(df):
    """Infer and fix data types - robust for messy data"""
    corrections = 0
    for col in df.columns:
        try:
            # Skip if already numeric or datetime
            if df[col].dtype in ['int64', 'float64', 'datetime64[ns]']:
                continue
            
            if df[col].dtype == 'object':
                # Clean the column first
                df[col] = df[col].apply(clean_text)
                
                # Try to convert to numeric if possible
                converted = pd.to_numeric(df[col], errors='coerce')
                valid_conversions = converted.notna().sum()
                total_non_null = df[col].notna().sum()
                
                # If >40% can be converted (lowered threshold for messy data)
                if total_non_null > 0 and (valid_conversions / total_non_null) > 0.4:
                    before_nulls = df[col].isna().sum()
                    df[col] = converted
                    after_nulls = df[col].isna().sum()
                    corrections += (after_nulls - before_nulls)
                else:
                    # Try datetime conversion
                    try:
                        date_converted = pd.to_datetime(df[col], errors='coerce', format='mixed')
                        valid_dates = date_converted.notna().sum()
                        if total_non_null > 0 and (valid_dates / total_non_null) > 0.4:
                            before_nulls = df[col].isna().sum()
                            df[col] = date_converted
                            after_nulls = df[col].isna().sum()
                            corrections += (after_nulls - before_nulls)
                    except:
                        pass
        except:
            pass
    return df, corrections


def impute_missing_values(df):
    """Impute missing values intelligently - robust for messy data"""
    filled = 0
    for col in df.columns:
        before_nulls = df[col].isna().sum()
        
        # Skip if no missing values
        if before_nulls == 0:
            continue
        
        # Skip if all values are missing
        if before_nulls == len(df):
            continue
        
        if df[col].dtype in ['int64', 'float64']:
            # Fill numeric with median (more robust than mean for outliers)
            median_val = df[col].median()
            if pd.notna(median_val):
                df.loc[:, col] = df[col].fillna(median_val)
        elif df[col].dtype == 'datetime64[ns]':
            # Fill datetime with mode or median
            if not df[col].mode().empty:
                df.loc[:, col] = df[col].fillna(df[col].mode()[0])
        else:
            # Fill categorical with mode
            mode_values = df[col].mode()
            if not mode_values.empty:
                df.loc[:, col] = df[col].fillna(mode_values[0])
            else:
                # If no mode, fill with 'Unknown' for text columns
                df.loc[:, col] = df[col].fillna('Unknown')
        
        after_nulls = df[col].isna().sum()
        filled += (before_nulls - after_nulls)
    
    return df, filled


def remove_outliers(df):
    """Remove outliers using IQR method - robust for messy data"""
    removed = 0
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    # Create a mask for rows to keep
    keep_mask = pd.Series([True] * len(df), index=df.index)
    
    for col in numeric_cols:
        # Skip if column has too few values
        valid_count = df[col].notna().sum()
        if valid_count < 4:  # Need at least 4 values for quartiles
            continue
        
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        
        # Skip if IQR is 0 (all values are the same)
        if IQR == 0:
            continue
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        # Update mask (keep rows within bounds or with NaN)
        col_mask = (df[col].isna()) | ((df[col] >= lower_bound) & (df[col] <= upper_bound))
        keep_mask = keep_mask & col_mask
    
    before = len(df)
    df = df[keep_mask]
    removed = before - len(df)
    # Reset index to avoid non-unique index issues
    df = df.reset_index(drop=True)
    
    return df, removed


def standardize_text(df):
    """Standardize text columns - robust for messy data"""
    corrections = 0
    for col in df.columns:
        if df[col].dtype == 'object':
            before_changes = 0
            after_changes = 0
            
            # Count non-null values before
            before_changes = df[col].notna().sum()
            
            # Apply robust text cleaning
            df[col] = df[col].apply(clean_text)
            
            # Standardize case (title case for names, etc.)
            df[col] = df[col].apply(lambda x: str(x).strip().title() if pd.notna(x) and str(x).lower() not in ['unknown', 'n/a', 'na'] else x)
            
            # Count changes
            after_changes = df[col].notna().sum()
            if before_changes != after_changes:
                corrections += abs(before_changes - after_changes)
            else:
                corrections += 1  # Count column as processed
    
    return df, corrections


def remove_empty_rows(df):
    """Remove rows that are completely empty"""
    before = len(df)
    df = df.dropna(how='all')
    removed = before - len(df)
    # Reset index to avoid non-unique index issues
    df = df.reset_index(drop=True)
    return df, removed
