import streamlit as st
from ui.api_client import APIClient
from ui.config import API_BASE_URL

def render_sidebar():
    """
    Hiển thị sidebar giám sát trạng thái kết nối Backend và hướng dẫn sử dụng
    """
    with st.sidebar:
        st.header("System Status")
        st.caption(f"Backend URL: '{API_BASE_URL}'")

        is_healthy, health_data = APIClient.check_health()

        if is_healthy:
            st.success("API Server: Online", icon="✅")
            st.markdown(f"**Model:** '{health_data.get('model_type', 'Unknown')}'")
            st.markdown(f"**Feature Service:** '{health_data.get('feature_service', 'Unknown')}'")
            st.markdown(f"**Features Count**: {health_data.get('feature_count', 0)}")
            
        else:
            st.error("API Server: Offline", icon="❌")
            st.error(health_data.get('error', 'No error info'))
            st.info("Restart: 'uv run python api/app.py'")


        st.divider()

        st.markdown("### HOW TO USE ")
        st.markdown("""
            - **Tab 1:** Query avaible customer in Feast Store
            - **Tab 2:** Query specific feature values of a customer in Feast Store (run on RAM only)
            - **Tab 3:** Check Data Contract & Metadata 
        
        """    
        )



            
            