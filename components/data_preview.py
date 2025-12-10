"""
Data preview components for displaying file information, column analysis, and quality metrics.
Provides visual representations of data before and after cleaning operations.
"""
import streamlit as st
import pandas as pd
from io import BytesIO

def render_file_preview(uploaded_file):
    """Render file preview immediately after upload"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">File Overview</div>', unsafe_allow_html=True)
    
    # File info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-label">Filename</div><div style="font-weight:600">{uploaded_file.name}</div></div>', unsafe_allow_html=True)
    with col2:
        file_size = uploaded_file.size / 1024
        size_str = f"{file_size/1024:.2f} MB" if file_size > 1024 else f"{file_size:.2f} KB"
        st.markdown(f'<div class="metric-card"><div class="metric-label">Size</div><div style="font-weight:600">{size_str}</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-label">Type</div><div style="font-weight:600">{uploaded_file.type}</div></div>', unsafe_allow_html=True)
    
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        uploaded_file.seek(0)
        
        st.markdown('<div style="font-size: 1.25rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">Sample Data</div>', unsafe_allow_html=True)
        st.dataframe(df.head(5), use_container_width=True)
        
        # Quick stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Rows", f"{len(df):,}")
        with col2:
            st.metric("Columns", len(df.columns))
        with col3:
            null_pct = (df.isna().sum().sum() / (len(df) * len(df.columns)) * 100) if len(df) > 0 else 0
            st.metric("Missing", f"{null_pct:.1f}%")
        with col4:
            st.metric("Duplicates", f"{df.duplicated().sum():,}")
        
        return df
    except Exception as e:
        st.error(f"Error previewing file: {str(e)}")
        return None

def render_column_analysis(df):
    """Render detailed column analysis"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Column Analysis</div>', unsafe_allow_html=True)
    
    analysis_data = []
    for col in df.columns:
        col_data = {
            'Column': col,
            'Type': str(df[col].dtype),
            'Non-Null': df[col].notna().sum(),
            'Null': df[col].isna().sum(),
            'Null %': f"{(df[col].isna().sum()/len(df)*100):.1f}%",
            'Unique': df[col].nunique(),
        }
        analysis_data.append(col_data)
    
    st.dataframe(pd.DataFrame(analysis_data), use_container_width=True, hide_index=True)

def render_data_quality_summary(df):
    """Render data quality summary"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Quality Metrics</div>', unsafe_allow_html=True)
    
    total_cells = len(df) * len(df.columns)
    null_cells = df.isna().sum().sum()
    duplicate_rows = df.duplicated().sum()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="card"><div style="font-size: 1.25rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">Completeness</div>', unsafe_allow_html=True)
        completeness = ((total_cells - null_cells) / total_cells * 100) if total_cells > 0 else 0
        st.progress(completeness / 100)
        st.caption(f"{completeness:.1f}% filled")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="card"><div style="font-size: 1.25rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">Uniqueness</div>', unsafe_allow_html=True)
        uniqueness = ((len(df) - duplicate_rows) / len(df) * 100) if len(df) > 0 else 0
        st.progress(uniqueness / 100)
        st.caption(f"{uniqueness:.1f}% unique rows")
        st.markdown('</div>', unsafe_allow_html=True)

def render_diff_view(df_before, df_after, tracker):
    """Render simple text-based diff summary"""
    if tracker.modified_cells:
        st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Change Log</div>', unsafe_allow_html=True)
        st.info(f"{len(tracker.modified_cells)} cells modified. See 'Cleaned Data' view for details.")