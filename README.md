# DataClean AI - Intelligent Data Cleaning Tool

A powerful Streamlit application for AI-powered data cleaning with Jupyter-style notebook visualization and comprehensive analytics.

## 🌟 Key Features

### 🤖 AI-Powered Cleaning
- **Conversational AI Assistant**: Chat with your data using natural language
- **AWS Bedrock Integration**: Powered by Claude 3.5 Sonnet and Amazon Titan
- **Smart Recommendations**: AI analyzes your data and suggests optimal cleaning operations
- **Quick Actions**: One-click buttons for common tasks (Clean All, Find Issues, Remove Duplicates, Fix Types)

### 📓 Jupyter-Style Notebook View
- **Cell-Based Execution**: See each transformation as a separate notebook cell
- **Before/After Comparison**: Visual side-by-side comparison for every operation
- **Transformation Statistics**: Detailed metrics for each step (rows changed, missing values fixed, etc.)
- **Interactive Exploration**: Expand/collapse cells to focus on what matters

### 📊 Comprehensive Analytics Dashboard
- **Quality Score**: Overall data quality rating (0-100) with improvement tracking
- **Column-Level Analysis**: Detailed statistics for each column before and after cleaning
- **Missing Data Heatmap**: Visual representation of missing values
- **Intelligent Insights**: AI-powered recommendations for further improvements
- **Change Tracking**: Track every modification at the cell level

### 🛠️ Powerful Cleaning Operations
- **Remove Duplicates**: Eliminate duplicate rows
- **Fix Data Types**: Auto-detect and convert column types
- **Impute Missing Values**: Fill missing values intelligently (median for numbers, mode for categories)
- **Remove Outliers**: Statistical outlier detection using IQR method
- **Standardize Text**: Normalize text formatting and casing
- **Remove Empty Rows**: Delete completely empty rows
- **Intelligent Cleaning**: Auto-detects email, date, phone, and price columns

### 🎨 Modern UI/UX
- **Dark Theme**: ChatGPT-inspired dark mode interface
- **Visual Change Tracking**: Modified cells highlighted in yellow, deleted rows in red
- **Responsive Design**: Works seamlessly on desktop and tablet
- **Real-time Updates**: Instant feedback on all operations

## 📁 Project Structure

```
├── app.py                          # Main entry point
├── requirements.txt                # Python dependencies
├── config/
│   ├── __init__.py
│   └── settings.py                # App configuration, colors, and CSS
├── core/
│   ├── __init__.py
│   └── app_controller.py          # Main application controller & AI integration
├── components/
│   ├── __init__.py
│   ├── ui.py                      # UI rendering components
│   ├── data_preview.py            # Data preview and analysis components
│   └── notebook_view.py           # Jupyter-style notebook cells & analytics
├── utils/
│   ├── __init__.py
│   ├── ai_advisor.py              # AI-powered data quality advisor
│   ├── conversational_agent.py    # Conversational AI for natural language commands
│   ├── validators.py              # Email, date, phone, price validation
│   ├── cleaners.py                # All cleaning operations
│   ├── file_handler.py            # File I/O & smart naming
│   └── change_tracker.py          # Track modifications & deletions
└── .streamlit/
    └── config.toml                # Streamlit configuration
```

## 🚀 Quick Start

**New to DataClean AI?** → Start with [QUICKSTART.md](QUICKSTART.md)

### TL;DR

```bash
# Install
pip install -r requirements.txt

# Run (works without AWS!)
streamlit run app.py
```

The app opens at `http://localhost:8501` 🎉

### Full Setup (with AI)

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Configure AWS** (for AI features)
```bash
aws configure
# Region: us-east-1
```

3. **Enable Bedrock models** → See [AWS_SETUP.md](AWS_SETUP.md)

4. **Run the app**
```bash
streamlit run app.py
```

### Documentation

- 📖 **[QUICKSTART.md](QUICKSTART.md)** - Get started in 5 minutes
- 🔧 **[AWS_SETUP.md](AWS_SETUP.md)** - Detailed AWS Bedrock setup
- 💡 **[EXAMPLES.md](EXAMPLES.md)** - Usage examples and patterns
- 📚 **README.md** (this file) - Complete documentation

## 🎬 Demo

### AI Assistant in Action
```
You: "Remove duplicates and fix missing values"

AI: "I'll help you clean this dataset! I notice you have 5 duplicate 
     rows and some missing values in the email column. I'll remove 
     the duplicates and fill in missing emails."

✅ Successfully applied 2 operations!
```

### Notebook-Style View
```
In [1]: Remove Duplicates
  Before: 1000 rows × 10 cols  →  After: 995 rows × 10 cols
  📊 5 duplicate rows removed

In [2]: Impute Missing Values  
  Before: 150 missing cells  →  After: 0 missing cells
  📊 150 values filled
```

### Analytics Dashboard
```
Quality Score: 85/100 (+15 improvement)
Rows Removed: 5 (0.5% of total)
Cells Modified: 150 (1.5% of total)
Missing Values Fixed: 150 (from 150 to 0)
```

## 💡 How to Use

### Method 1: AI Assistant (Recommended)
1. Upload your CSV or Excel file
2. Go to the **🤖 AI Assistant** tab
3. Type natural language commands like:
   - "Remove all duplicates and fix missing values"
   - "Clean everything"
   - "Find issues in my data"
4. Click **Send** or use Quick Action buttons
5. Watch as AI analyzes and cleans your data automatically!

### Method 2: Manual Mode
1. Upload your file
2. Go to the **🛠️ Manual Mode** tab
3. Click **Analyze Quality** to get AI recommendations
4. Select cleaning operations manually
5. Click **Run Cleaning**

### Method 3: Data Preview & Analytics
1. **📊 Data Preview**: Explore your raw data with statistics
2. **📈 Analytics**: View comprehensive transformation analytics after cleaning

## 🧹 Cleaning Operations

| Operation | Description | What It Does |
|-----------|-------------|--------------|
| **Remove Duplicates** | Eliminate duplicate rows | Finds and removes exact duplicate rows, resets index |
| **Fix Data Types** | Auto-detect and convert types | Converts text to numbers/dates where appropriate (>40% threshold) |
| **Impute Missing Values** | Fill missing values intelligently | Numeric: median, Categorical: mode, Dates: mode |
| **Remove Outliers** | Statistical outlier detection | Uses IQR method (Q1 - 1.5×IQR, Q3 + 1.5×IQR) |
| **Standardize Text** | Normalize text formatting | Removes extra whitespace, standardizes casing |
| **Remove Empty Rows** | Delete completely empty rows | Removes rows where all values are null |

## 🎯 Smart Features

### 1. Intelligent Column Detection
The app automatically detects and cleans:
- **Email columns**: Validates format using regex, marks invalid as NaN
- **Phone columns**: Cleans formatting, validates minimum length
- **Date columns**: Parses 15+ date formats (ISO, US, EU, with/without time)
- **Price columns**: Removes currency symbols ($, €, £), converts to float
- **Numeric columns**: Cleans and converts text numbers
- **Text columns**: Removes control characters, normalizes whitespace

### 2. Visual Change Tracking
- **Modified cells**: Highlighted in yellow
- **Deleted rows**: Highlighted in red
- **Cell-level tracking**: See exactly what changed and where

### 3. Notebook-Style Execution
- Each operation shown as a separate cell (like Jupyter)
- Before/after preview for every transformation
- Detailed statistics per operation
- Expandable/collapsible cells

### 4. Comprehensive Analytics
- **Quality Score**: 0-100 rating based on completeness and uniqueness
- **Column-Level Stats**: Nulls fixed, unique values, type changes
- **Missing Data Heatmap**: Visual representation of data gaps
- **Intelligent Insights**: AI-powered recommendations for improvements

### 5. Smart File Naming
Example: `sales_data_cleaned_dedup_types_impute_20241209_143022.csv`
- Original filename preserved
- Operations applied included
- Timestamp for version tracking

## 🏗️ Architecture

### Design Pattern: MVC
- **Model**: `utils/` - Data processing, AI integration, validation
- **View**: `components/` - UI rendering, notebook cells, analytics
- **Controller**: `core/app_controller.py` - Application flow, AI orchestration

### Key Components

| Component | Purpose |
|-----------|---------|
| **AppController** | Orchestrates cleaning workflow, handles AI chat |
| **ConversationalAgent** | Natural language processing for data commands |
| **AIDataAdvisor** | Analyzes data quality and provides recommendations |
| **ChangeTracker** | Tracks all modifications and deletions at cell level |
| **Notebook View** | Jupyter-style visualization of transformations |
| **Cleaners** | Pure functions for data transformations |
| **Validators** | Robust validation for email, date, phone, price, etc. |

### AI Integration

The app uses **AWS Bedrock** with multiple models:
1. **Primary**: Claude 3.5 Sonnet (best for conversations)
2. **Fallback**: Claude 3 Haiku (faster, cheaper)
3. **Backup**: Amazon Titan Text Express
4. **Offline Mode**: Rule-based fallback when AI unavailable

## ⚙️ Configuration

### Customize Settings
Edit `config/settings.py` to modify:
- **Colors**: Dark theme palette
- **Operations**: Add/remove cleaning operations
- **File Naming**: Customize output filename patterns
- **CSS**: Adjust UI styling

### AWS Bedrock Setup
If AI features aren't working:
1. Check AWS credentials: `aws sts get-caller-identity`
2. Verify region is `us-east-1`
3. Enable model access in AWS Console
4. Check IAM permissions for `bedrock:InvokeModel`

## 🛠️ Development

### Adding New Cleaning Operations

1. **Create the function** in `utils/cleaners.py`:
```python
def my_new_operation(df):
    """Description of what it does"""
    # Your logic here
    changes = 0
    # ... process dataframe
    return df, changes
```

2. **Add metadata** in `config/settings.py`:
```python
CLEANING_OPERATIONS = {
    "my_operation": {
        "name": "My Operation",
        "description": "What it does"
    }
}
```

3. **Register in controller** (`core/app_controller.py`):
```python
self.cleaning_operations_map = {
    "my_operation": my_new_operation,
}
```

### Adding New Validators

1. Add function to `utils/validators.py`
2. Use in `intelligent_clean()` function in `utils/cleaners.py`
3. Add column name patterns to detect when to apply

### Customizing UI

- **Colors**: Modify `COLORS` dict in `config/settings.py`
- **Layout**: Edit components in `components/ui.py`
- **CSS**: Update `load_custom_css()` in `config/settings.py`
- **Analytics**: Extend `components/notebook_view.py`

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional cleaning operations
- More AI models support
- Enhanced visualizations
- Export to multiple formats
- Batch processing
- API endpoint

## 📝 License

MIT License - feel free to use in your projects!

## 🐛 Troubleshooting

### AI Not Working
- **Check AWS credentials**: `aws configure list`
- **Verify Bedrock access**: Check AWS Console → Bedrock → Model access
- **Region**: Must be `us-east-1` or another Bedrock-supported region
- **Fallback mode**: App works without AI using rule-based logic

### Performance Issues
- **Large files**: Consider sampling for preview (already implemented)
- **Memory**: Close other applications
- **Streamlit**: Clear cache with `st.cache_data.clear()`

### Data Not Cleaning Properly
- **Check column names**: Intelligent cleaning relies on column name patterns
- **Data types**: Some operations require specific data types
- **Manual mode**: Use manual selection if AI suggestions aren't optimal

## 📧 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review AWS Bedrock documentation for AI features
