"""
Application configuration and settings.
Defines color schemes, cleaning operations metadata, file naming conventions, and custom CSS styling.
"""
import streamlit as st

# UI Colors - Dark Mode Palette (ChatGPT Style)
COLORS = {
    "background": "#343541",
    "sidebar": "#202123",
    "card_bg": "#444654",
    "text_primary": "#ececf1",
    "text_secondary": "#c5c5d2",
    "accent": "#10a37f",
    "border": "#565869",
    "modified_row": "rgba(234, 179, 8, 0.2)",  # Translucent Yellow
    "deleted_row": "rgba(239, 68, 68, 0.2)",   # Translucent Red
    "added_row": "rgba(16, 163, 127, 0.2)"     # Translucent Green
}

# Cleaning operations metadata
CLEANING_OPERATIONS = {
    "remove_duplicates": {
        "name": "Remove Duplicates",
        "description": "Eliminate duplicate rows from dataset"
    },
    "fix_data_types": {
        "name": "Fix Data Types",
        "description": "Auto-detect and convert column types"
    },
    "impute_missing": {
        "name": "Impute Missing Values",
        "description": "Fill missing values intelligently"
    },
    "remove_outliers": {
        "name": "Remove Outliers",
        "description": "Remove statistical outliers (IQR method)"
    },
    "standardize_text": {
        "name": "Standardize Text",
        "description": "Normalize text formatting and casing"
    },
    "remove_empty": {
        "name": "Remove Empty Rows",
        "description": "Delete completely empty rows"
    }
}

FILE_NAMING = {
    "prefix": "cleaned",
    "timestamp_format": "%Y%m%d_%H%M%S",
    "include_operations": True
}

def load_custom_css():
    """Inject custom CSS for the Dark Theme"""
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* Global Reset & Font */
        * {
            font-family: 'Inter', sans-serif !important;
        }
        
        /* Main Container Background */
        .stApp {
            background-color: #343541;
        }
        
        /* Hide default Streamlit elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {
            color: #ececf1 !important;
            font-weight: 600 !important;
        }
        
        p, div, span {
            color: #ececf1;
        }
        
        /* Custom Card Style */
        .card {
            background-color: #444654;
            border: 1px solid #565869;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        }
        
        /* Metric Cards */
        .metric-card {
            background-color: #444654;
            border: 1px solid #565869;
            border-radius: 6px;
            padding: 1rem;
            text-align: center;
            transition: transform 0.2s;
        }
        .metric-card:hover {
            border-color: #10a37f;
        }
        .metric-value {
            font-size: 1.8rem;
            font-weight: 700;
            color: #10a37f;
        }
        .metric-label {
            font-size: 0.875rem;
            color: #c5c5d2;
            margin-top: 0.25rem;
        }
        
        /* Buttons */
        .stButton > button {
            background-color: #444654;
            color: #ececf1;
            border: 1px solid #565869;
            border-radius: 4px;
            padding: 0.5rem 1rem;
            font-weight: 500;
            transition: all 0.2s;
        }
        .stButton > button:hover {
            border-color: #10a37f;
            background-color: #40414f;
            color: #fff;
        }
        
        /* Primary Buttons (Green) */
        .stButton > button[kind="primary"] {
            background-color: #10a37f !important;
            border-color: #10a37f !important;
            color: white !important;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #0d8c6d !important;
        }
        
        /* File Uploader */
        [data-testid="stFileUploader"] {
            background-color: #444654;
            border: 1px dashed #565869;
            border-radius: 8px;
            padding: 2rem;
        }
        [data-testid="stFileUploader"]:hover {
            border-color: #10a37f;
        }
        
        /* Dataframes */
        [data-testid="stDataFrame"] {
            border: 1px solid #565869;
            border-radius: 6px;
            overflow: hidden;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 20px;
            border-bottom: 1px solid #565869;
        }
        .stTabs [data-baseweb="tab"] {
            background-color: transparent;
            color: #c5c5d2;
            border: none;
            padding-bottom: 10px;
        }
        .stTabs [aria-selected="true"] {
            color: #10a37f !important;
            border-bottom: 2px solid #10a37f !important;
        }
        
        /* Inputs */
        .stTextInput input {
            background-color: #40414f;
            border: 1px solid #565869;
            color: white;
            border-radius: 6px;
        }
        .stTextInput input:focus {
            border-color: #10a37f;
            box-shadow: 0 0 0 1px #10a37f;
        }
        
        /* Custom Header */
        .app-header {
            padding: 1.5rem 0;
            border-bottom: 1px solid #565869;
            margin-bottom: 2rem;
        }
        .app-title {
            font-size: 1.5rem;
            font-weight: 700;
            color: #ececf1;
        }
        .app-subtitle {
            color: #c5c5d2;
            font-size: 0.9rem;
        }
        
        /* Chat Interface */
        .chat-container {
            background-color: #444654;
            border: 1px solid #565869;
            border-radius: 8px;
            height: 500px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .chat-message {
            padding: 1.5rem;
            border-bottom: 1px solid #2d2d3a;
        }
        .user-message {
            background-color: #343541;
        }
        .agent-message {
            background-color: #444654;
        }
        .message-label {
            font-weight: 700;
            margin-bottom: 0.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        /* Badges */
        .badge {
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.8rem;
            font-weight: 500;
        }
        .badge-warning { background: rgba(234, 179, 8, 0.2); color: #facc15; }
        .badge-info { background: rgba(59, 130, 246, 0.2); color: #60a5fa; }
        .badge-success { background: rgba(16, 163, 127, 0.2); color: #10a37f; }
        
        /* Notebook Cells */
        .notebook-cell {
            background-color: #444654;
            border: 1px solid #565869;
            border-radius: 8px;
            margin-bottom: 1.5rem;
            overflow: hidden;
        }
        .cell-header {
            background-color: #40414f;
            padding: 0.75rem 1rem;
            border-bottom: 1px solid #565869;
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        .cell-number {
            font-family: 'Monaco', 'Menlo', monospace;
            color: #10a37f;
            font-weight: 600;
        }
        .cell-operation {
            color: #ececf1;
            font-weight: 500;
        }
        .cell-output {
            padding: 1rem;
        }
        
        /* Fix expander overlapping issues */
        .streamlit-expanderHeader {
            background-color: #444654 !important;
            border: 1px solid #565869 !important;
            border-radius: 6px !important;
            margin-bottom: 0.5rem !important;
            z-index: 1 !important;
        }
        .streamlit-expanderContent {
            background-color: #444654 !important;
            border: 1px solid #565869 !important;
            border-top: none !important;
            border-radius: 0 0 6px 6px !important;
            margin-bottom: 1rem !important;
            z-index: 1 !important;
        }
        
        /* Fix form submit button positioning */
        .stForm > div:last-child {
            margin-top: 0.5rem !important;
        }
        
        /* Ensure proper spacing between elements */
        .element-container {
            margin-bottom: 1rem !important;
        }
        </style>
    """, unsafe_allow_html=True)

def configure_page():
    """Configure Streamlit page settings"""
    st.set_page_config(
        page_title="DataClean AI",
        page_icon="💎",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    # Load the CSS immediately after page config
    load_custom_css()