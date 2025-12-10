"""
Main entry point for DataClean AI application.
Initializes the Streamlit app and runs the main controller.
"""
import streamlit as st
from config.settings import configure_page
from core.app_controller import AppController

def main():
    configure_page()
    
    app = AppController()
    
    # 3. Run the App
    app.run()

if __name__ == "__main__":
    main()