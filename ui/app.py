import streamlit as st
from ui.config import APP_TITLE, PAGE_ICON
from ui.components.sidebar import render_sidebar
from ui.views.tab_lookup import render_tab_lookup

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=PAGE_ICON,
    layout='wide',
    initial_sidebar_state='expanded'
)

render_sidebar()

st.title(f"{PAGE_ICON} {APP_TITLE}")
st.markdown("Churn prediction for telco customers using Feast Feature Store and FastAPI")

render_tab_lookup()