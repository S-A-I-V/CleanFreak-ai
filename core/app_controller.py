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
    render_data_quality_summary, render_diff_view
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
            "remove_outliers": remove_outliers,
            "standardize_text": standardize_text,
            "remove_empty": remove_empty_rows
        }
        self.ai_advisor = AIDataAdvisor()
        self.conversational_agent = ConversationalAgent()
    
    def run(self):
        """Run the main application"""
        # render_header()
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
        
        # Handle quick actions
        if user_input == "clean_all":
            user_input = "Clean everything - remove duplicates, fix data types, impute missing values, remove outliers, and standardize text"
        elif user_input == "find_issues":
            user_input = "Analyze my data and tell me what issues you found"
        elif user_input == "remove_duplicates":
            user_input = "Remove all duplicate rows from my dataset"
        elif user_input == "fix_data_types":
            user_input = "Fix all data types in my dataset"
        
        # Get AI response
        with st.spinner("AI is thinking..."):
            response = self.conversational_agent.chat(user_input, df_original)
        
        # Add AI response to chat history
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response['message']
        })
        
        # Execute actions if any
        if response.get('actions'):
            actions = response['actions']
            
            # Map actions to operation keys
            valid_actions = []
            for action in actions:
                action_clean = action.strip().lower()
                if action_clean in self.cleaning_operations_map:
                    valid_actions.append(action_clean)
            
            if valid_actions:
                with st.spinner("🔄 Applying transformations..."):
                    self._process_cleaning(
                        df_original, 
                        valid_actions,
                        original_row_count,
                        original_null_count,
                        original_filename
                    )
                
                # Add success message to chat
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': f"Successfully applied {len(valid_actions)} operations! Check the results below."
                })
        
        # Rerun to show updated chat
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
            user_action = render_chat_interface(self.conversational_agent, df_original)
            
            # Handle AI chat interactions
            if user_action:
                self._handle_ai_chat(user_action, df_original, original_row_count, original_null_count, uploaded_file.name)
        
        with tab2:
            render_data_preview(df_original, "Raw Data Preview", show_stats=True)
            render_column_analysis(df_original)
            render_data_quality_summary(df_original)
            render_missing_data_heatmap(df_original)
        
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
                        self._process_cleaning(
                            df_original, selected_operations, 
                            original_row_count, original_null_count,
                            uploaded_file.name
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
        """Process data cleaning operations with notebook-style visualization"""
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
            
            # Store in session state for analytics tab
            st.session_state['cleaned_df'] = df_cleaned
            st.session_state['tracker'] = tracker
            st.session_state['transformation_cells'] = transformation_cells
            
            self._display_results(
                df_original, df_cleaned, tracker,
                original_row_count, rows_removed, total_corrections,
                original_null_count, final_null_count,
                operation_results, selected_operations, original_filename,
                transformation_cells
            )
    
    def _display_results(self, df_original, df_cleaned, tracker,
                        original_row_count, rows_removed, cells_corrected,
                        original_null_count, final_null_count,
                        operation_results, selected_operations, original_filename,
                        transformation_cells=None):
        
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
        
        # Analytics Dashboard
        st.markdown("---")
        render_analytics_dashboard(df_original, df_cleaned, tracker)
        render_data_insights(df_original, df_cleaned)
            
        filename = generate_filename(original_filename, selected_operations)
        csv_buffer = create_download_link(df_cleaned)
        render_download_button(csv_buffer, filename)