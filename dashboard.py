import streamlit as st
import pandas as pd
import time
import json 
import os
from analyzer import MarketMetrics

st.set_page_config(page_title="Order Book Agent", layout="wide")
st.title("📊 Real-Time Order Book Analyzer")

# Placeholder for live data
placeholder = st.empty()
metrics_container = st.container()
chart_container = st.container()

def run_dashboard():
    # We will share data via a simple session state or file for this demo
    # In production, use Redis or WebSockets to push to Frontend
    st.title("🤖 AI-Enhanced Order Book Agent")
    
    # Create columns for Metrics and AI Insight
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Market Metrics")
        placeholder = st.empty()
        
    with col2:
        st.subheader("🧠 AI Strategic Insight")
        ai_placeholder = st.empty()

    while True:
        time.sleep(1)
        try:
            # 1. Load Metrics (Existing)
            df = pd.read_csv('signals.csv')
            if not df.empty:
                last_row = df.iloc[-1]
                with placeholder.container():
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Mid Price", f"${last_row['mid_price']:.2f}")
                    c2.metric("Imbalance", f"{last_row['imbalance_score']:.2f}")
                    c3.metric("Signal", last_row['signal'])
            
            # 2. Load AI Insight (New)
            if os.path.exists('llm_insight.json'):
                with open('llm_insight.json', 'r') as f:
                    insight_data = json.load(f)
                
                # Check if insight is fresh (within last 60 seconds)
                is_fresh = (time.time() - insight_data['time']) < 60
                color = "green" if is_fresh else "gray"
                
                with ai_placeholder.container():
                    st.markdown(f"""
                    <div style="padding: 15px; border-radius: 5px; background-color: #f0f2f6; border-left: 5px solid {color};">
                        <p style="color: #333; font-size: 14px;">{insight_data['commentary']}</p>
                        <p style="color: #666; font-size: 10px;">Updated: {time.strftime('%H:%M:%S', time.localtime(insight_data['time']))}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Waiting for AI analysis...")

        except Exception as e:
            st.error(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    run_dashboard()