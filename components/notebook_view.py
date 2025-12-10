"""
Jupyter-style notebook view for data transformations.
Renders transformation steps as interactive cells with before/after comparisons and analytics.
"""
import streamlit as st
import pandas as pd
from config.settings import COLORS


def render_notebook_cell(cell_number, operation_name, df_before, df_after, tracker, operation_result):
    """Render a single notebook-style cell showing transformation"""
    
    st.markdown(f"""
        <div style="
            background-color: #444654;
            border: 1px solid #565869;
            border-radius: 8px;
            margin-bottom: 1.5rem;
            overflow: hidden;
        ">
            <div style="
                background-color: #40414f;
                padding: 0.75rem 1rem;
                border-bottom: 1px solid #565869;
                display: flex;
                align-items: center;
                gap: 1rem;
            ">
                <span style="
                    font-family: 'Monaco', 'Menlo', monospace;
                    color: #10a37f;
                    font-weight: 600;
                ">In [{cell_number}]:</span>
                <span style="
                    color: #ececf1;
                    font-weight: 500;
                ">{operation_name}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Show the operation details
    with st.expander(f"{operation_name} - View Results", expanded=True):
        # Show key metrics first
        rows_changed = df_before.shape[0] - df_after.shape[0]
        cols_changed = df_before.shape[1] - df_after.shape[1]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Rows", f"{df_after.shape[0]:,}", delta=f"{rows_changed:,}" if rows_changed != 0 else "0")
        with col2:
            st.metric("Columns", f"{df_after.shape[1]:,}", delta=f"{cols_changed:,}" if cols_changed != 0 else "0")
        with col3:
            st.metric("Changes", f"{operation_result:,}")
        
        st.markdown("---")
        
        # Show data comparison
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Before**")
            st.dataframe(df_before.head(10), use_container_width=True, height=300)
            st.caption(f"Shape: {df_before.shape[0]:,} rows × {df_before.shape[1]} cols")
        
        with col2:
            st.markdown("**After**")
            st.dataframe(df_after.head(10), use_container_width=True, height=300)
            st.caption(f"Shape: {df_after.shape[0]:,} rows × {df_after.shape[1]} cols")
        
        # Show detailed statistics
        render_transformation_stats(df_before, df_after, operation_result)
        
        # Show changed rows if any
        if rows_changed > 0:
            st.markdown("**Impact Summary**")
            if operation_name in ["Remove Duplicates", "Remove Outliers", "Remove Empty Rows"]:
                st.info(f"Removed {rows_changed:,} rows")
            else:
                st.info(f"Modified {operation_result:,} values")
        
        # Show diff view for changed data
        render_diff_view(df_before, df_after, operation_name)


def render_transformation_stats(df_before, df_after, operation_result):
    """Render statistics about the transformation"""
    st.markdown("**Detailed Impact**")
    
    col1, col2, col3, col4 = st.columns(4)
    
    rows_changed = df_before.shape[0] - df_after.shape[0]
    cols_changed = df_before.shape[1] - df_after.shape[1]
    
    with col1:
        missing_before = df_before.isna().sum().sum()
        missing_after = df_after.isna().sum().sum()
        missing_change = missing_before - missing_after
        st.metric("Missing Values", f"{missing_after:,}", delta=f"-{missing_change:,}" if missing_change > 0 else f"{missing_change:,}")
    
    with col2:
        unique_before = sum(df_before.nunique())
        unique_after = sum(df_after.nunique())
        unique_change = unique_after - unique_before
        st.metric("Unique Values", f"{unique_after:,}", delta=f"{unique_change:,}" if unique_change != 0 else "0")
    
    with col3:
        duplicates_before = df_before.duplicated().sum()
        duplicates_after = df_after.duplicated().sum()
        dup_change = duplicates_before - duplicates_after
        st.metric("Duplicates", f"{duplicates_after:,}", delta=f"-{dup_change:,}" if dup_change > 0 else f"{dup_change:,}")
    
    with col4:
        data_types_before = len(df_before.dtypes.unique())
        data_types_after = len(df_after.dtypes.unique())
        type_change = data_types_after - data_types_before
        st.metric("Data Types", f"{data_types_after}", delta=f"{type_change}" if type_change != 0 else "0")


def render_analytics_dashboard(df_original, df_cleaned, tracker):
    """Render comprehensive analytics dashboard"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Data Transformation Analytics</div>', unsafe_allow_html=True)
    
    # Overall metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        rows_removed = len(df_original) - len(df_cleaned)
        pct_removed = (rows_removed / len(df_original) * 100) if len(df_original) > 0 else 0
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Rows Removed</div>
                <div class="metric-value" style="color: #ef4444;">{rows_removed:,}</div>
                <div style="font-size: 0.8rem; color: #c5c5d2;">{pct_removed:.1f}% of total</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        cells_modified = len(tracker.modified_cells)
        total_cells = len(df_original) * len(df_original.columns)
        pct_modified = (cells_modified / total_cells * 100) if total_cells > 0 else 0
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Cells Modified</div>
                <div class="metric-value" style="color: #eab308;">{cells_modified:,}</div>
                <div style="font-size: 0.8rem; color: #c5c5d2;">{pct_modified:.2f}% of total</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        missing_before = df_original.isna().sum().sum()
        missing_after = df_cleaned.isna().sum().sum()
        missing_improvement = missing_before - missing_after
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Missing Values Fixed</div>
                <div class="metric-value" style="color: #10a37f;">{missing_improvement:,}</div>
                <div style="font-size: 0.8rem; color: #c5c5d2;">From {missing_before:,} to {missing_after:,}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        quality_before = calculate_quality_score(df_original)
        quality_after = calculate_quality_score(df_cleaned)
        quality_improvement = quality_after - quality_before
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Quality Score</div>
                <div class="metric-value" style="color: #10a37f;">{quality_after:.0f}/100</div>
                <div style="font-size: 0.8rem; color: #c5c5d2;">+{quality_improvement:.0f} improvement</div>
            </div>
        """, unsafe_allow_html=True)
    
    # Column-level analysis
    st.markdown("---")
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Column-Level Changes</div>', unsafe_allow_html=True)
    
    column_changes = []
    for col in df_original.columns:
        if col in df_cleaned.columns:
            before_nulls = df_original[col].isna().sum()
            after_nulls = df_cleaned[col].isna().sum()
            nulls_fixed = before_nulls - after_nulls
            
            before_unique = df_original[col].nunique()
            after_unique = df_cleaned[col].nunique()
            
            column_changes.append({
                'Column': col,
                'Type': str(df_cleaned[col].dtype),
                'Nulls Before': before_nulls,
                'Nulls After': after_nulls,
                'Nulls Fixed': nulls_fixed,
                'Unique Before': before_unique,
                'Unique After': after_unique
            })
    
    if column_changes:
        changes_df = pd.DataFrame(column_changes)
        st.dataframe(changes_df, use_container_width=True, hide_index=True)


def calculate_quality_score(df):
    """Calculate data quality score (0-100)"""
    if len(df) == 0:
        return 0
    
    total_cells = len(df) * len(df.columns)
    null_cells = df.isna().sum().sum()
    null_percentage = (null_cells / total_cells * 100) if total_cells > 0 else 0
    
    duplicate_count = df.duplicated().sum()
    duplicate_percentage = (duplicate_count / len(df) * 100) if len(df) > 0 else 0
    
    # Calculate score
    score = 100
    score -= min(null_percentage, 30)  # Penalize up to 30 points for nulls
    score -= min(duplicate_percentage * 2, 20)  # Penalize up to 20 for duplicates
    
    return max(0, score)


def render_missing_data_heatmap(df):
    """Render missing data visualization"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Missing Data Heatmap</div>', unsafe_allow_html=True)
    
    missing_data = df.isna().sum()
    missing_pct = (missing_data / len(df) * 100).round(2)
    
    # Create visualization data
    viz_data = pd.DataFrame({
        'Column': missing_data.index,
        'Missing Count': missing_data.values,
        'Missing %': missing_pct.values
    })
    
    viz_data = viz_data[viz_data['Missing Count'] > 0].sort_values('Missing Count', ascending=False)
    
    if len(viz_data) > 0:
        st.dataframe(viz_data, use_container_width=True, hide_index=True)
    else:
        st.success("No missing data detected!")


def render_diff_view(df_before, df_after, operation_name):
    """Render GitLab-style diff view showing only changed rows"""
    
    # Only show diff for operations that modify data (not remove rows)
    if operation_name in ["Remove Duplicates", "Remove Outliers", "Remove Empty Rows"]:
        return
    
    st.markdown("**Changed Data (Diff View)**")
    
    # Find rows that have changes
    if len(df_before) == len(df_after):
        # Same number of rows, check for cell-level changes
        changed_rows = []
        for idx in range(min(len(df_before), len(df_after))):
            if not df_before.iloc[idx].equals(df_after.iloc[idx]):
                changed_rows.append(idx)
        
        if changed_rows:
            # Show only first 10 changed rows
            display_rows = changed_rows[:10]
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Before (Original)**")
                st.dataframe(df_before.iloc[display_rows], use_container_width=True, height=200)
            
            with col2:
                st.markdown("**After (Modified)**")
                st.dataframe(df_after.iloc[display_rows], use_container_width=True, height=200)
            
            if len(changed_rows) > 10:
                st.caption(f"Showing first 10 of {len(changed_rows)} changed rows")
        else:
            st.info("No row-level changes detected (changes may be at column level)")
    else:
        st.info(f"Row count changed: {len(df_before)} → {len(df_after)} rows")


def render_data_insights(df_original, df_cleaned):
    """Render intelligent insights about the data transformation"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Insights & Recommendations</div>', unsafe_allow_html=True)
    
    insights = []
    
    # Check for remaining issues
    remaining_nulls = df_cleaned.isna().sum().sum()
    if remaining_nulls > 0:
        insights.append({
            'type': 'warning',
            'message': f"{remaining_nulls:,} missing values remain in the dataset"
        })
    else:
        insights.append({
            'type': 'success',
            'message': "All missing values have been handled"
        })
    
    # Check for duplicates
    remaining_dups = df_cleaned.duplicated().sum()
    if remaining_dups > 0:
        insights.append({
            'type': 'warning',
            'message': f"{remaining_dups:,} duplicate rows still exist"
        })
    else:
        insights.append({
            'type': 'success',
            'message': "No duplicate rows detected"
        })
    
    # Check data types
    object_cols = df_cleaned.select_dtypes(include=['object']).columns
    if len(object_cols) > 0:
        insights.append({
            'type': 'info',
            'message': f"{len(object_cols)} columns are still text type - consider converting if they contain numbers"
        })
    
    # Display insights
    for insight in insights:
        if insight['type'] == 'success':
            st.success(insight['message'])
        elif insight['type'] == 'warning':
            st.warning(insight['message'])
        else:
            st.info(insight['message'])
