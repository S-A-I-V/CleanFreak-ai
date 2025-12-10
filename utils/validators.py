"""
Data validation utilities - Robust for ugliest data.
Provides validators and cleaners for emails, dates, prices, phone numbers, text, and numeric values.
"""
import re
import pandas as pd
import numpy as np
from datetime import datetime


def validate_email(email):
    """Validate email format using regex - handles messy data"""
    if pd.isna(email):
        return email
    
    # Convert to string and clean
    email_str = str(email).strip().lower()
    
    # Handle empty strings
    if not email_str or email_str == 'nan' or email_str == 'none':
        return np.nan
    
    # Remove common junk
    email_str = re.sub(r'\s+', '', email_str)  # Remove all whitespace
    email_str = re.sub(r'[<>"\']', '', email_str)  # Remove brackets and quotes
    
    # Enhanced email pattern
    pattern = r'^[a-zA-Z0-9][a-zA-Z0-9._%+-]*@[a-zA-Z0-9][a-zA-Z0-9.-]*\.[a-zA-Z]{2,}$'
    
    if re.match(pattern, email_str):
        return email_str
    
    return np.nan


def parse_date_smart(date_val):
    """Parse dates with multiple format support - handles messy data"""
    if pd.isna(date_val):
        return date_val
    
    # Convert to string and clean
    date_str = str(date_val).strip()
    
    # Handle empty or invalid strings
    if not date_str or date_str.lower() in ['nan', 'none', 'null', '', 'n/a', 'na']:
        return np.nan
    
    # Remove common junk
    date_str = re.sub(r'[^\d\-/.\s:]', '', date_str)  # Keep only date-related chars
    date_str = date_str.strip()
    
    if not date_str:
        return np.nan
    
    # Extended date formats (most common first for performance)
    date_formats = [
        '%Y-%m-%d', '%Y/%m/%d', '%Y.%m.%d',  # ISO formats
        '%d-%m-%Y', '%d/%m/%Y', '%d.%m.%Y',  # EU formats
        '%m-%d-%Y', '%m/%d/%Y', '%m.%d.%Y',  # US formats
        '%Y%m%d',                             # Compact format
        '%d-%b-%Y', '%d/%b/%Y',               # With month names
        '%b %d, %Y', '%B %d, %Y',             # Long formats
        '%Y-%m-%d %H:%M:%S',                  # With time
        '%d/%m/%Y %H:%M:%S',
        '%m/%d/%Y %H:%M:%S',
    ]
    
    # Try each format
    for fmt in date_formats:
        try:
            return pd.to_datetime(date_str, format=fmt)
        except:
            continue
    
    # Try pandas auto-detection as fallback
    try:
        parsed = pd.to_datetime(date_str, infer_datetime_format=True)
        # Validate reasonable date range (1900-2100)
        if parsed.year >= 1900 and parsed.year <= 2100:
            return parsed
    except:
        pass
    
    return np.nan


def clean_price(price_val):
    """Remove currency symbols and convert to float - handles messy data"""
    if pd.isna(price_val):
        return price_val
    
    # Convert to string
    price_str = str(price_val).strip()
    
    # Handle empty or invalid strings
    if not price_str or price_str.lower() in ['nan', 'none', 'null', '', 'n/a', 'na']:
        return np.nan
    
    # Remove common junk and currency symbols
    # Keep: digits, decimal point, minus sign
    cleaned = re.sub(r'[^\d.\-]', '', price_str)
    
    # Handle multiple decimal points (keep only first)
    parts = cleaned.split('.')
    if len(parts) > 2:
        cleaned = parts[0] + '.' + ''.join(parts[1:])
    
    # Handle multiple minus signs (keep only first)
    if cleaned.count('-') > 1:
        if cleaned.startswith('-'):
            cleaned = '-' + cleaned.replace('-', '')
        else:
            cleaned = cleaned.replace('-', '')
    
    # Handle empty result
    if not cleaned or cleaned == '.' or cleaned == '-':
        return np.nan
    
    try:
        value = float(cleaned)
        # Validate reasonable range (avoid extreme outliers from parsing errors)
        if abs(value) > 1e15:  # Unreasonably large
            return np.nan
        return value
    except:
        return np.nan


def clean_phone(phone_val):
    """Clean phone numbers - handles messy data"""
    if pd.isna(phone_val):
        return phone_val
    
    phone_str = str(phone_val).strip()
    
    # Handle empty
    if not phone_str or phone_str.lower() in ['nan', 'none', 'null', '', 'n/a', 'na']:
        return np.nan
    
    # Keep only digits and +
    cleaned = re.sub(r'[^\d+]', '', phone_str)
    
    # Validate minimum length (at least 7 digits)
    if len(cleaned.replace('+', '')) < 7:
        return np.nan
    
    return cleaned


def clean_text(text_val):
    """Clean text fields - handles messy data"""
    if pd.isna(text_val):
        return text_val
    
    text_str = str(text_val).strip()
    
    # Handle empty
    if not text_str or text_str.lower() in ['nan', 'none', 'null', '', 'n/a', 'na']:
        return np.nan
    
    # Remove excessive whitespace
    text_str = re.sub(r'\s+', ' ', text_str)
    
    # Remove control characters
    text_str = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text_str)
    
    return text_str.strip()


def clean_numeric(num_val):
    """Clean numeric values - handles messy data"""
    if pd.isna(num_val):
        return num_val
    
    # If already numeric, return
    if isinstance(num_val, (int, float)):
        return num_val
    
    num_str = str(num_val).strip()
    
    # Handle empty
    if not num_str or num_str.lower() in ['nan', 'none', 'null', '', 'n/a', 'na']:
        return np.nan
    
    # Remove common junk
    cleaned = re.sub(r'[^\d.\-+eE]', '', num_str)
    
    if not cleaned or cleaned in ['.', '-', '+']:
        return np.nan
    
    try:
        return float(cleaned)
    except:
        return np.nan
