"""
UI components for the DataClean AI interface.
Provides reusable widgets for headers, data previews, cleaning options, metrics, and chat interface.
"""
import streamlit as st
import pandas as pd
from config.settings import COLORS

def render_header():
    """Render clean ChatGPT-style header with improved spacing"""
    st.markdown("""
        <div class="app-header" style="padding-bottom: 2rem;">
            <div>
                <div class="app-title">DataClean AI</div>
                <div class="app-subtitle" style="margin-top: 0.5rem;">Transform messy data into clean insights</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def render_file_uploader():
    """Render file upload widget"""
    # Wrapped in a container to ensure consistent width
    with st.container():
        return st.file_uploader(
            "Upload your CSV or Excel file",
            type=['csv', 'xlsx', 'xls'],
            help="Supported formats: CSV, Excel",
            label_visibility="collapsed"
        )

def render_data_preview(df, title="Data Preview", show_stats=True):
    """Render clean data preview with statistics"""
    # Added wrapper for better visual hierarchy
    st.markdown(f'<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">{title}</div>', unsafe_allow_html=True)
    
    if show_stats:
        # Improved metric card spacing
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f'<div class="metric-card"><div class="metric-label">Rows</div><div class="metric-value">{len(df):,}</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><div class="metric-label">Columns</div><div class="metric-value">{len(df.columns)}</div></div>', unsafe_allow_html=True)
        with col3:
            null_pct = (df.isna().sum().sum() / (len(df) * len(df.columns)) * 100) if len(df) > 0 else 0
            st.markdown(f'<div class="metric-card"><div class="metric-label">Missing</div><div class="metric-value">{null_pct:.1f}%</div></div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="metric-card"><div class="metric-label">Duplicates</div><div class="metric-value">{df.duplicated().sum():,}</div></div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True) # Spacing
    st.dataframe(df, use_container_width=True, hide_index=False, height=400)

def render_comparison_view(df_before, df_after, tracker=None):
    """Render before/after comparison view"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Before & After Comparison</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="card" style="margin-bottom: 10px;"><strong>Original Data</strong></div>', unsafe_allow_html=True)
        st.dataframe(df_before.head(10), use_container_width=True)
        st.caption(f"Rows: {len(df_before):,} | Missing: {df_before.isna().sum().sum():,}")
    
    with col2:
        st.markdown('<div class="card" style="margin-bottom: 10px;"><strong>Cleaned Data</strong></div>', unsafe_allow_html=True)
        
        if tracker:
            # Show with highlighting
            df_display = df_after.head(10).copy()
            if not df_display.index.is_unique:
                df_display = df_display.reset_index(drop=True)
            
            def highlight_modifications(row):
                styles = [''] * len(row)
                for i, col in enumerate(df_display.columns):
                    if tracker.is_cell_modified(row.name, col):
                        styles[i] = f'background-color: {COLORS["modified_row"]}'
                return styles
            
            try:
                styled_df = df_display.style.apply(highlight_modifications, axis=1)
                st.dataframe(styled_df, use_container_width=True)
            except:
                st.dataframe(df_display, use_container_width=True)
        else:
            st.dataframe(df_after.head(10), use_container_width=True)
        
        st.caption(f"Rows: {len(df_after):,} | Missing: {df_after.isna().sum().sum():,}")

def render_cleaning_options(cleaning_operations):
    """Render modern cleaning options in a GRID layout"""
    # Initialize session state for checkboxes if not exists
    if 'selected_operations' not in st.session_state:
        st.session_state.selected_operations = []
    
    # Start Card Wrapper
    st.markdown('<div class="card" style="margin-bottom: 1rem; border-bottom: 1px solid #565869; padding-bottom: 20px; font-size: 1.25rem; font-weight: 600; color: #ececf1;">Select Operations</div>', unsafe_allow_html=True)    
    # Use 2 Columns to make the UI look denser and cleaner
    col1, col2 = st.columns(2)
    
    # Iterate with index to split between columns
    for i, (op_key, op_data) in enumerate(cleaning_operations.items()):
        target_col = col1 if i % 2 == 0 else col2
        with target_col:
            checked = st.checkbox(
                f"{op_data['name']}", 
                key=f"manual_{op_key}",
                help=op_data["description"],
                value=op_key in st.session_state.selected_operations
            )
            
            # Update session state based on checkbox
            if checked and op_key not in st.session_state.selected_operations:
                st.session_state.selected_operations.append(op_key)
            elif not checked and op_key in st.session_state.selected_operations:
                st.session_state.selected_operations.remove(op_key)
    
    # End Card Wrapper
    st.markdown('</div>', unsafe_allow_html=True)
    
    return st.session_state.selected_operations

def render_metrics(original_row_count, rows_removed, cells_corrected, original_null_count, final_null_count):
    """Render clean metrics"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Cleaning Results</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Processed Rows</div>
                <div class="metric-value">{original_row_count:,}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Removed Rows</div>
                <div class="metric-value" style="color: #ef4444;">{rows_removed:,}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Cells Fixed</div>
                <div class="metric-value" style="color: #eab308;">{cells_corrected:,}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Final Nulls</div>
                <div class="metric-value">{final_null_count:,}</div>
            </div>
        """, unsafe_allow_html=True)

def render_operation_breakdown(operation_results):
    """Render operation breakdown"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Operation Breakdown</div>', unsafe_allow_html=True)
    with st.expander("View Details", expanded=True):
        for operation, result in operation_results:
            st.markdown(f"""
                <div style="display:flex; justify-content:space-between; border-bottom:1px solid #565869; padding: 12px 0;">
                    <span style="font-weight: 500;">{operation}</span>
                    <span style="color: #10a37f; font-weight:bold;">{result:,} changes</span>
                </div>
            """, unsafe_allow_html=True)

def render_highlighted_data(df, tracker):
    """Render cleaned data with highlighted modifications"""
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Deep Dive: Changes</div>', unsafe_allow_html=True)
    
    df_display = df.head(20).copy()
    if not df_display.index.is_unique:
        df_display = df_display.reset_index(drop=True)
    
    def highlight_modifications(row):
        styles = [''] * len(row)
        for i, col in enumerate(df_display.columns):
            if tracker.is_cell_modified(row.name, col):
                styles[i] = f'background-color: {COLORS["modified_row"]}'
        return styles
    
    try:
        styled_df = df_display.style.apply(highlight_modifications, axis=1)
        st.dataframe(styled_df, use_container_width=True)
    except:
        st.dataframe(df_display, use_container_width=True)
    
    st.markdown(f"""
        <div style="margin-top: 10px;">
            <span class="badge badge-warning">Modified Cell</span>
        </div>
    """, unsafe_allow_html=True)

def render_deleted_rows(df_original, tracker):
    """Render deleted rows section"""
    deleted_count = len(tracker.deleted_rows)
    
    if deleted_count > 0:
        st.markdown(f'<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Deleted Rows ({deleted_count})</div>', unsafe_allow_html=True)
        with st.expander("Show removed data"):
            try:
                if tracker.deleted_data and len(tracker.deleted_data) > 0:
                    deleted_df = pd.DataFrame(tracker.deleted_data[:20])
                else:
                    valid_indices = [idx for idx in tracker.deleted_rows if idx in df_original.index]
                    if len(valid_indices) > 0:
                        deleted_df = df_original.loc[valid_indices[:20]].copy()
                    else:
                        st.info(f"{deleted_count} rows were removed during cleaning")
                        return
                
                deleted_df = deleted_df.reset_index(drop=True)
                
                def highlight_deleted(row):
                    return [f'background-color: {COLORS["deleted_row"]}'] * len(row)
                
                try:
                    styled_deleted = deleted_df.style.apply(highlight_deleted, axis=1)
                    st.dataframe(styled_deleted, use_container_width=True)
                except:
                    st.dataframe(deleted_df, use_container_width=True)
                
                if deleted_count > 20:
                    st.caption(f"Showing first 20 of {deleted_count} deleted rows")
            except:
                st.info("Could not render deleted rows preview")

def render_download_button(csv_buffer, filename):
    """Render download button"""
    st.markdown("---")
    st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Export</div>', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 2])
    with col1:
        st.download_button(
            label="Download CSV",
            data=csv_buffer,
            file_name=filename,
            mime="text/csv",
            type="primary",
            use_container_width=True
        )

def render_ai_insights(insights):
    """Render AI insights"""
    score = insights.get("quality_score", 0)
    
    # Determine color
    if score >= 80: score_color = "#10a37f"
    elif score >= 60: score_color = "#eab308"
    else: score_color = "#ef4444"
    
    st.markdown(f"""
        <div class="card" style="border-left: 4px solid {score_color}; padding: 1.5rem;">
            <div style="font-size: 0.875rem; color: #c5c5d2; text-transform: uppercase; letter-spacing: 1px;">Data Quality Score</div>
            <div style="font-size: 2.5rem; font-weight: 700; color: {score_color}; margin: 10px 0;">{score}/100</div>
            <div style="font-size: 0.9rem; color: #ececf1;">Based on statistical analysis</div>
        </div>
    """, unsafe_allow_html=True)
    
    if insights.get("issues"):
        st.markdown("**Issues Detected:**")
        st.markdown('<div style="display: flex; flex-wrap: wrap; gap: 8px;">', unsafe_allow_html=True)
        for issue in insights["issues"]:
            st.markdown(f'<span class="badge badge-warning">{issue}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

def render_chat_interface(agent, df):
    """Render ChatGPT-style chat interface with functional AI"""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'pending_actions' not in st.session_state:
        st.session_state.pending_actions = None
    
    # Chat History Container
    chat_container = st.container()
    with chat_container:
        if st.session_state.chat_history:
            for msg in st.session_state.chat_history:
                role_class = "user-message" if msg['role'] == 'user' else "agent-message"
                label = "You" if msg['role'] == 'user' else "AI Assistant"
                
                st.markdown(f"""
                    <div class="chat-message {role_class}">
                        <div class="message-label">{label}</div>
                        <div style="color: #ececf1; line-height: 1.6;">{msg['content']}</div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("""
                <div style="text-align: center; padding: 2rem 1rem; color: #c5c5d2;">
                    <div style="color: #ececf1; font-size: 1.5rem; font-weight: 600; margin-bottom: 1rem;">👋 Hi! I'm your data cleaning assistant</div>
                    <p>I can help you clean your data using natural language. Just tell me what you want to do!</p>
                    <div style="margin-top: 1.5rem; font-size: 0.9rem;">
                        <p><strong>Try saying:</strong></p>
                        <p>• "Find issues in my data"</p>
                        <p>• "Remove duplicates and fix missing values"</p>
                        <p>• "Clean everything"</p>
                        <p>• "Fix the data types in my dataset"</p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    
    # Quick Actions
    st.markdown('<div style="font-size: 1.1rem; font-weight: 600; color: #ececf1; margin-top: 1.5rem; margin-bottom: 0.5rem;">Quick Actions</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    
    with c1: 
        if st.button("🧹 Clean All", use_container_width=True, key="quick_clean_all", help="Remove duplicates, fix types, fill missing values"): 
            return "clean_all"
    with c2:
        if st.button("🔍 Find Issues", use_container_width=True, key="quick_find_issues", help="Analyze data quality and identify problems"):
            return "find_issues"
    with c3:
        if st.button("🗑️ Remove Dups", use_container_width=True, key="quick_remove_dups", help="Remove duplicate rows"):
            return "remove_duplicates"
    with c4:
        if st.button("🔧 Fix Types", use_container_width=True, key="quick_fix_types", help="Convert columns to correct data types"):
            return "fix_data_types"
    
    # Input Area with form for Enter key support
    st.markdown('<div style="margin-top: 1rem;">', unsafe_allow_html=True)
    
    with st.form(key="chat_form", clear_on_submit=True):
        col1, col2 = st.columns([6, 1])
        
        with col1:
            user_input = st.text_input(
                "Message DataClean AI...", 
                key="chat_input_field", 
                label_visibility="collapsed", 
                placeholder="E.g., 'Remove duplicates and fill missing values' or 'What issues do you see in my data?'"
            )
        
        with col2:
            send_button = st.form_submit_button("Send", type="primary", use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Handle user input - make it more responsive
    if send_button and user_input:
        # Store the input and trigger processing
        st.session_state['pending_user_input'] = user_input
        st.rerun()
    
    # Check for pending input
    if 'pending_user_input' in st.session_state:
        pending_input = st.session_state['pending_user_input']
        del st.session_state['pending_user_input']
        return pending_input
    
    return None

def render_instructions():
    """Render landing page"""
    st.markdown("""
    <div style="text-align: center; margin-top: 3rem; margin-bottom: 3rem;">
        <div style="font-size: 3rem; margin-bottom: 1rem; background: linear-gradient(to right, #10a37f, #2e8b57); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 700;">DataClean AI</div>
        <p style="color: #c5c5d2; font-size: 1.2rem;">
            The modern way to clean data. Fast, Intelligent, Visual.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
            <div class="card">
                <div style="font-size: 1.5rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">Lightning Fast</div>
                <p style="font-size: 0.95rem; color: #c5c5d2;">Process thousands of rows instantly using optimized pandas algorithms.</p>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
            <div class="card">
                <div style="font-size: 1.5rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">AI Powered</div>
                <p style="font-size: 0.95rem; color: #c5c5d2;">Chat with your data using natural language. Just ask and it's done.</p>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
            <div class="card">
                <div style="font-size: 1.5rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">Visual Tracking</div>
                <p style="font-size: 0.95rem; color: #c5c5d2;">See exactly what changed. Every modification and deletion is highlighted.</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='text-align:center; margin-top: 3rem; color: #c5c5d2;'>Drag and drop a file above to begin</div>", unsafe_allow_html=True)