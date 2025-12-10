"""
Data preview components for displaying file information, column analysis, and quality metrics.
Provides visual representations of data before and after cleaning operations.
"""
import streamlit as st
import pandas as pd
import numpy as np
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
    """Render detailed column analysis with data science metrics"""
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
            'Cardinality': f"{(df[col].nunique()/len(df)*100):.1f}%"
        }
        
        # Add numeric-specific metrics
        if pd.api.types.is_numeric_dtype(df[col]):
            col_data.update({
                'Mean': f"{df[col].mean():.2f}" if pd.notna(df[col].mean()) else 'N/A',
                'Std': f"{df[col].std():.2f}" if pd.notna(df[col].std()) else 'N/A',
                'Min': f"{df[col].min():.2f}" if pd.notna(df[col].min()) else 'N/A',
                'Max': f"{df[col].max():.2f}" if pd.notna(df[col].max()) else 'N/A',
                'Skewness': f"{df[col].skew():.2f}" if pd.notna(df[col].skew()) else 'N/A',
                'Kurtosis': f"{df[col].kurtosis():.2f}" if pd.notna(df[col].kurtosis()) else 'N/A'
            })
        else:
            col_data.update({
                'Mean': 'N/A', 'Std': 'N/A', 'Min': 'N/A', 
                'Max': 'N/A', 'Skewness': 'N/A', 'Kurtosis': 'N/A'
            })
        
        analysis_data.append(col_data)
    
    st.dataframe(pd.DataFrame(analysis_data), use_container_width=True, hide_index=True)

def render_data_quality_summary(df):
    """Render comprehensive data quality summary with data science metrics"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Data Science Metrics</div>', unsafe_allow_html=True)
    
    # Calculate comprehensive metrics
    total_cells = len(df) * len(df.columns)
    null_cells = df.isna().sum().sum()
    duplicate_rows = df.duplicated().sum()
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    # Memory usage
    memory_mb = df.memory_usage(deep=True).sum() / 1024**2
    
    # Data sparsity
    sparsity = (null_cells / total_cells * 100) if total_cells > 0 else 0
    
    # Column type distribution
    col1, col2, col3, col4 = st.columns(4)
    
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
    
    with col3:
        st.markdown('<div class="card"><div style="font-size: 1.25rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">Memory Usage</div>', unsafe_allow_html=True)
        st.metric("Size", f"{memory_mb:.2f} MB")
        st.caption(f"{memory_mb/len(df)*1000:.1f} KB/row")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="card"><div style="font-size: 1.25rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">Data Density</div>', unsafe_allow_html=True)
        density = 100 - sparsity
        st.progress(density / 100)
        st.caption(f"{density:.1f}% dense")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Advanced metrics row
    st.markdown('<div style="margin-top: 1rem;">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Numeric Columns", len(numeric_cols), f"{len(numeric_cols)/len(df.columns)*100:.0f}%")
    with col2:
        st.metric("Categorical Columns", len(categorical_cols), f"{len(categorical_cols)/len(df.columns)*100:.0f}%")
    with col3:
        avg_cardinality = df.nunique().mean()
        st.metric("Avg Cardinality", f"{avg_cardinality:.1f}", f"{avg_cardinality/len(df)*100:.1f}%")
    with col4:
        correlation_strength = 0
        if len(numeric_cols) > 1:
            corr_matrix = df[numeric_cols].corr().abs()
            correlation_strength = corr_matrix.where(np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)).stack().mean()
        st.metric("Avg Correlation", f"{correlation_strength:.3f}" if correlation_strength > 0 else "N/A")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_diff_view(df_before, df_after, tracker):
    """Render simple text-based diff summary"""
    if tracker.modified_cells:
        st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Change Log</div>', unsafe_allow_html=True)
        st.info(f"{len(tracker.modified_cells)} cells modified. See 'Cleaned Data' view for details.")

def render_transformation_summary(df_before, df_after, operations_applied=None):
    """Render transformation impact summary"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Transformation Impact</div>', unsafe_allow_html=True)
    
    # Calculate changes
    rows_changed = len(df_before) - len(df_after)
    null_before = df_before.isna().sum().sum()
    null_after = df_after.isna().sum().sum()
    null_fixed = null_before - null_after
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Rows Removed", f"{rows_changed:,}", f"{rows_changed/len(df_before)*100:.1f}%" if len(df_before) > 0 else "0%")
    with col2:
        st.metric("Missing Values Fixed", f"{null_fixed:,}", f"-{null_fixed/null_before*100:.1f}%" if null_before > 0 else "0%")
    with col3:
        memory_before = df_before.memory_usage(deep=True).sum() / 1024**2
        memory_after = df_after.memory_usage(deep=True).sum() / 1024**2
        memory_saved = memory_before - memory_after
        st.metric("Memory Saved", f"{memory_saved:.2f} MB", f"-{memory_saved/memory_before*100:.1f}%" if memory_before > 0 else "0%")
    with col4:
        quality_improvement = (null_fixed / (len(df_before) * len(df_before.columns)) * 100) if len(df_before) > 0 else 0
        st.metric("Quality Improvement", f"+{quality_improvement:.1f}%")
    
    # Operations applied
    if operations_applied:
        st.markdown('<div style="font-size: 1.25rem; font-weight: 600; color: #ececf1; margin-top: 1rem; margin-bottom: 0.5rem;">Operations Applied</div>', unsafe_allow_html=True)
        for i, op in enumerate(operations_applied, 1):
            st.markdown(f"**{i}.** {op}")

def render_statistical_comparison(df_before, df_after):
    """Render statistical comparison between before and after"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Statistical Comparison</div>', unsafe_allow_html=True)
    
    numeric_cols = df_before.select_dtypes(include=[np.number]).columns
    
    if len(numeric_cols) > 0:
        comparison_data = []
        for col in numeric_cols:
            if col in df_after.columns:
                comparison_data.append({
                    'Column': col,
                    'Mean Before': f"{df_before[col].mean():.2f}" if pd.notna(df_before[col].mean()) else 'N/A',
                    'Mean After': f"{df_after[col].mean():.2f}" if pd.notna(df_after[col].mean()) else 'N/A',
                    'Std Before': f"{df_before[col].std():.2f}" if pd.notna(df_before[col].std()) else 'N/A',
                    'Std After': f"{df_after[col].std():.2f}" if pd.notna(df_after[col].std()) else 'N/A',
                    'Nulls Before': df_before[col].isna().sum(),
                    'Nulls After': df_after[col].isna().sum()
                })
        
        if comparison_data:
            st.dataframe(pd.DataFrame(comparison_data), use_container_width=True, hide_index=True)
    else:
        st.info("No numeric columns available for statistical comparison.")