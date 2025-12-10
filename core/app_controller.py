"""
Main application controller that orchestrates data cleaning workflows.
Handles file uploads, AI chat interactions, manual cleaning operations, and result visualization.
"""
import streamlit as st
from utils.cleaners import (
    intelligent_clean, remove_duplicates, fix_data_types,
    impute_missing_values, remove_outliers, standardize_text, remove_empty_rows
)
from utils.file_handler import load_file, create_download_link, generate_filename
from utils.change_tracker import ChangeTracker
from utils.ai_advisor import AIDataAdvisor
from utils.conversational_agent import ConversationalAgent
from components.ui import (
    render_file_uploader, render_data_preview,
    render_cleaning_options, render_metrics, render_operation_breakdown,
    render_download_button, render_instructions, render_deleted_rows,
    render_highlighted_data, render_ai_insights, render_chat_interface,
    render_comparison_view
)
from components.data_preview import (
    render_column_analysis, 
    render_data_quality_summary, render_transformation_summary, render_statistical_comparison
)
from components.notebook_view import (
    render_notebook_cell, render_analytics_dashboard,
    render_missing_data_heatmap, render_data_insights
)
from config.settings import CLEANING_OPERATIONS, load_custom_css

class AppController:
    """Main application controller"""
    
    def __init__(self):
        # Load the dark theme CSS
        load_custom_css()
        
        self.cleaning_operations_map = {
            "remove_duplicates": remove_duplicates,
            "fix_data_types": fix_data_types,
            "impute_missing": impute_missing_values,
            "impute_missing_values": impute_missing_values,
            "remove_outliers": remove_outliers,
            "standardize_text": standardize_text,
            "remove_empty": remove_empty_rows,
            "remove_empty_rows": remove_empty_rows
        }
        self.ai_advisor = AIDataAdvisor()
        self.conversational_agent = ConversationalAgent()
    
    def run(self):
        """Run the main application"""
        # App header
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem; padding: 1rem 0;">
            <div style="font-size: 3rem; font-weight: 700; background: linear-gradient(to right, #10a37f, #2e8b57); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">DataClean AI</div>
            <div style="color: #c5c5d2; font-size: 1.1rem;">Intelligent Data Cleaning Tool</div>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = render_file_uploader()
        
        if uploaded_file is not None:
            self._handle_file_upload(uploaded_file)
        else:
            render_instructions()
    
    def _handle_ai_chat(self, user_input, df_original, original_row_count, original_null_count, original_filename):
        """Handle AI chat interactions and execute cleaning operations"""
        
        # Add user message to chat history
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_input
        })
        
        # Handle quick actions with better prompts
        if user_input == "clean_all":
            user_input = "Please clean my entire dataset - remove duplicates, fix data types, fill missing values, remove outliers, and standardize text formatting"
        elif user_input == "find_issues":
            user_input = "Please analyze my data quality and tell me what issues you found. Just identify problems, don't clean anything yet."
        elif user_input == "remove_duplicates":
            user_input = "Please remove all duplicate rows from my dataset"
        elif user_input == "fix_data_types":
            user_input = "Please fix the data types in my dataset by converting columns to appropriate types"
        
        # Get AI response
        with st.spinner("AI is thinking..."):
            response = self.conversational_agent.chat(user_input, df_original)
        
        # Add AI response to chat history
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response['message']
        })
        
        # Execute actions if any
        if response.get('actions') and response['actions'] != []:
            actions = [a.strip() for a in response['actions'] if a.strip()]
            
            # Map actions to operation keys
            valid_actions = []
            for action in actions:
                action_clean = action.strip().lower().replace(' ', '_')
                # Handle common variations
                if action_clean in self.cleaning_operations_map:
                    valid_actions.append(action_clean)
                elif action_clean == 'impute_missing':
                    valid_actions.append('impute_missing_values')
            
            if valid_actions:
                with st.spinner("Applying transformations..."):
                    self._process_cleaning(
                        df_original, 
                        valid_actions,
                        original_row_count,
                        original_null_count,
                        original_filename
                    )
                    # Mark as cleaned by AI, not manual
                    st.session_state['cleaned_by_manual'] = False
                
                # Add detailed success message to chat
                operations_applied = []
                if 'transformation_cells' in st.session_state:
                    operations_applied = [cell['operation_name'] for cell in st.session_state['transformation_cells']]
                
                success_msg = f"✅ Successfully applied {len(valid_actions)} operations:\n"
                for i, op in enumerate(operations_applied, 1):
                    result = st.session_state['transformation_cells'][i-1]['result']
                    success_msg += f"\n{i}. {op}: {result:,} changes"
                
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': success_msg
                })
                
                # Force rerun to show results
                st.rerun()
    
    def _handle_file_upload(self, uploaded_file):
        """Handle file upload and processing"""
        df_original = load_file(uploaded_file)
        
        if df_original is None:
            return
        
        # Store original data in session state
        if 'original_df' not in st.session_state:
            st.session_state['original_df'] = df_original
        
        # Store original metrics
        original_row_count = len(df_original)
        original_null_count = df_original.isna().sum().sum()
        
        st.success(f"Loaded: {uploaded_file.name}")
        
        # Create tabs
        tab1, tab2, tab3, tab4 = st.tabs(["AI Assistant", "Data Preview", "Manual Mode", "Analytics"])
        
        with tab1:
            # Conversational AI Interface
            st.markdown('<div style="font-size: 2rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem; text-align: center;">AI Data Cleaning Assistant</div>', unsafe_allow_html=True)
            st.markdown('<div style="text-align: center; color: #c5c5d2; margin-bottom: 2rem;">Chat with me to clean your data using natural language</div>', unsafe_allow_html=True)
            
            # Show data context for AI
            if df_original is not None:
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Rows", f"{len(df_original):,}")
                with col2:
                    st.metric("Columns", f"{len(df_original.columns)}")
                with col3:
                    missing_pct = (df_original.isna().sum().sum() / (len(df_original) * len(df_original.columns)) * 100)
                    st.metric("Missing", f"{missing_pct:.1f}%")
                with col4:
                    st.metric("Duplicates", f"{df_original.duplicated().sum():,}")
                
                st.markdown("---")
            
            # Chat interface
            user_action = render_chat_interface(self.conversational_agent, df_original)
            
            # Handle AI chat interactions
            if user_action:
                self._handle_ai_chat(user_action, df_original, original_row_count, original_null_count, uploaded_file.name)
            
            # Show compact results if available
            if 'cleaned_df' in st.session_state and 'transformation_cells' in st.session_state:
                st.markdown("---")
                
                # Quick summary
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Original Data**")
                    st.dataframe(df_original.head(3), use_container_width=True, height=150)
                with col2:
                    st.markdown("**Cleaned Data**")
                    st.dataframe(st.session_state['cleaned_df'].head(3), use_container_width=True, height=150)
                
                # Transformation summary
                st.markdown('<div style="font-size: 1.1rem; font-weight: 600; color: #ececf1; margin: 1rem 0 0.5rem 0;">What I Did:</div>', unsafe_allow_html=True)
                for i, cell in enumerate(st.session_state['transformation_cells'], 1):
                    st.markdown(f"**{i}.** {cell['operation_name']} - {cell['result']:,} changes")
                
                # Download button
                st.markdown("---")
                filename = generate_filename(uploaded_file.name, ['ai_cleaned'])
                csv_buffer = create_download_link(st.session_state['cleaned_df'])
                st.download_button(
                    label="Download Cleaned Data",
                    data=csv_buffer,
                    file_name=filename,
                    mime="text/csv",
                    type="primary",
                    use_container_width=True
                )
        
        with tab2:
            # Raw Data Section with clear demarcation
            st.markdown('<div style="background: linear-gradient(90deg, #1f2937, #374151); padding: 1rem; border-radius: 8px; margin-bottom: 2rem; border-left: 4px solid #3b82f6;">', unsafe_allow_html=True)
            st.markdown('<div style="font-size: 2rem; font-weight: 700; color: #ececf1; margin-bottom: 0.5rem;">📊 Raw Data Analysis</div>', unsafe_allow_html=True)
            st.markdown('<div style="color: #c5c5d2; margin-bottom: 1rem;">Original dataset before any transformations</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            render_data_preview(df_original, "Data Preview", show_stats=True)
            
            st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
            render_column_analysis(df_original)
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
            render_data_quality_summary(df_original)
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
            render_missing_data_heatmap(df_original)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Transformed Data Section (if available) with clear demarcation
            if 'cleaned_df' in st.session_state:
                st.markdown('<div style="margin-top: 3rem;"></div>', unsafe_allow_html=True)
                st.markdown('<div style="background: linear-gradient(90deg, #065f46, #047857); padding: 1rem; border-radius: 8px; margin-bottom: 2rem; border-left: 4px solid #10b981;">', unsafe_allow_html=True)
                st.markdown('<div style="font-size: 2rem; font-weight: 700; color: #ececf1; margin-bottom: 0.5rem;">✨ Transformed Data Analysis</div>', unsafe_allow_html=True)
                st.markdown('<div style="color: #c5c5d2; margin-bottom: 1rem;">Dataset after AI-powered cleaning operations</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
                render_data_preview(st.session_state['cleaned_df'], "Cleaned Data Preview", show_stats=True)
                
                # Show transformation impact with spacing
                st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
                operations_applied = []
                if 'transformation_cells' in st.session_state:
                    operations_applied = [cell['operation_name'] for cell in st.session_state['transformation_cells']]
                render_transformation_summary(st.session_state['original_df'], st.session_state['cleaned_df'], operations_applied)
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
                render_column_analysis(st.session_state['cleaned_df'])
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
                render_data_quality_summary(st.session_state['cleaned_df'])
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
                render_statistical_comparison(st.session_state['original_df'], st.session_state['cleaned_df'])
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown('<div style="margin: 2rem 0 1rem 0;">', unsafe_allow_html=True)
                render_missing_data_heatmap(st.session_state['cleaned_df'])
                st.markdown('</div>', unsafe_allow_html=True)
        
        with tab3:
            col1, col2 = st.columns([1, 1])
            with col1:
                st.markdown('<div style="font-size: 1.25rem; font-weight: 600; color: #ececf1; margin-bottom: 0.5rem;">AI Analysis</div>', unsafe_allow_html=True)
                if st.button("Analyze Quality", use_container_width=True):
                    with st.spinner("Analyzing..."):
                        insights = self.ai_advisor.analyze_dataset(df_original)
                        st.session_state['ai_insights'] = insights
                
                if 'ai_insights' in st.session_state:
                    render_ai_insights(st.session_state['ai_insights'])
            
            with col2:
                selected_operations = render_cleaning_options(CLEANING_OPERATIONS)
                
                if st.button("Run Cleaning", type="primary", use_container_width=True):
                    if not selected_operations:
                        st.warning("Select an operation first.")
                    else:
                        # Run the processing (Logic only)
                        self._process_cleaning(
                            df_original, selected_operations, 
                            original_row_count, original_null_count,
                            uploaded_file.name
                        )
                        # Clear selections after processing
                        st.session_state.selected_operations = []
            
            # VIEW LOGIC FOR TAB 3 - Show detailed results ONLY if cleaned by manual mode
            if ('cleaned_df' in st.session_state and 'metrics' in st.session_state and 
                st.session_state.get('cleaned_by_manual', False)):
                m = st.session_state['metrics']
                
                # Show the heavy display function here specifically for Manual Mode
                self._display_results(
                    df_original, 
                    st.session_state['cleaned_df'], 
                    st.session_state['tracker'],
                    m['original_rows'], m['rows_removed'], m['cells_corrected'],
                    m['original_nulls'], m['final_nulls'],
                    st.session_state.get('last_operation_results', []), 
                    [], # operations list
                    m['filename']
                )
        
        with tab4:
            # Show analytics if cleaning has been performed
            if 'cleaned_df' in st.session_state and 'tracker' in st.session_state:
                render_analytics_dashboard(
                    st.session_state['original_df'],
                    st.session_state['cleaned_df'],
                    st.session_state['tracker']
                )
                render_data_insights(
                    st.session_state['original_df'],
                    st.session_state['cleaned_df']
                )
            else:
                st.info("Analytics will appear here after you clean your data using AI Assistant or Manual Mode.")
    
    def _process_cleaning(self, df_original, selected_operations, 
                         original_row_count, original_null_count, original_filename):
        """Process data cleaning operations ONLY. Does NOT render results. Updates session_state."""
        with st.spinner("Processing..."):
            tracker = ChangeTracker(df_original)
            df_cleaned = df_original.copy()
            
            # Apply intelligent clean first
            df_cleaned, smart_corrections = intelligent_clean(df_cleaned)
            tracker.track_modifications(df_original, df_cleaned)
            
            total_removed = 0
            total_corrections = smart_corrections
            operation_results = []
            transformation_cells = []
            
            cell_number = 1
            
            # Track each operation as a notebook cell
            for operation_key in selected_operations:
                op_func = self.cleaning_operations_map[operation_key]
                df_before = df_cleaned.copy()
                df_cleaned, result = op_func(df_cleaned)
                
                tracker.track_modifications(df_before, df_cleaned)
                tracker.track_deletions(df_before, df_cleaned)
                
                operation_name = CLEANING_OPERATIONS[operation_key]["name"]
                operation_results.append((operation_name, result))
                
                # Store transformation cell data
                transformation_cells.append({
                    'cell_number': cell_number,
                    'operation_name': operation_name,
                    'df_before': df_before.copy(),
                    'df_after': df_cleaned.copy(),
                    'result': result
                })
                cell_number += 1
                
                if operation_key in ["remove_duplicates", "remove_outliers", "remove_empty"]:
                    total_removed += result
                else:
                    total_corrections += result
            
            final_row_count = len(df_cleaned)
            final_null_count = df_cleaned.isna().sum().sum()
            rows_removed = original_row_count - final_row_count
            
            # CRITICAL FIX: Save to Session State, BUT DO NOT RENDER HERE
            st.session_state['cleaned_df'] = df_cleaned
            st.session_state['tracker'] = tracker
            st.session_state['transformation_cells'] = transformation_cells
            
            # Save metrics for manual mode display if needed
            st.session_state['last_operation_results'] = operation_results
            st.session_state['metrics'] = {
                'original_rows': original_row_count,
                'rows_removed': rows_removed,
                'cells_corrected': total_corrections,
                'original_nulls': original_null_count,
                'final_nulls': final_null_count,
                'filename': original_filename
            }
            
            # Track which tab performed the cleaning
            st.session_state['cleaned_by_manual'] = True
    
    def _display_results(self, df_original, df_cleaned, tracker,
                        original_row_count, rows_removed, cells_corrected,
                        original_null_count, final_null_count,
                        operation_results, selected_operations, original_filename,
                        transformation_cells=None):
        
        # Reload CSS to ensure it persists
        load_custom_css()
        
        st.markdown("---")
        st.markdown('<div style="font-size: 2rem; font-weight: 600; color: #ececf1; margin-top: 1rem; margin-bottom: 1rem;">Transformation Results</div>', unsafe_allow_html=True)
        
        # Show notebook-style cells if available
        if transformation_cells:
            st.markdown('<div style="font-size: 1.75rem; font-weight: 600; color: #ececf1; margin-bottom: 1rem;">Transformation Steps</div>', unsafe_allow_html=True)
            for cell in transformation_cells:
                render_notebook_cell(
                    cell['cell_number'],
                    cell['operation_name'],
                    cell['df_before'],
                    cell['df_after'],
                    tracker,
                    cell['result']
                )
        
        st.markdown("---")
        render_metrics(original_row_count, rows_removed, cells_corrected, original_null_count, final_null_count)
        render_operation_breakdown(operation_results)
        render_comparison_view(df_original, df_cleaned, tracker)
        render_highlighted_data(df_cleaned, tracker)
        
        if tracker.deleted_rows:
            render_deleted_rows(df_original, tracker)
        
        # Remove analytics dashboard from manual mode results
        # Analytics are now only in Tab 4
            
        filename = generate_filename(original_filename, selected_operations)
        csv_buffer = create_download_link(df_cleaned)
        render_download_button(csv_buffer, filename)