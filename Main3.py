import streamlit as st
import pandas as pd
import time
import random
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="HydraGuard v2.4",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Custom Styling (The "Cyberpunk" look) ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
    
    .main { background-color: #09090b; color: #fafafa; font-family: 'JetBrains Mono', monospace; }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    
    .metric-card {
        background: #18181b;
        border: 1px solid #27272a;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }
    
    .log-container {
        height: 300px;
        overflow-y: auto;
        background: #09090b;
        border: 1px solid #27272a;
        padding: 10px;
        font-size: 0.8rem;
    }
    
    .water-tank {
        height: 400px;
        width: 100%;
        background: #18181b;
        border: 2px solid #27272a;
        position: relative;
        border-radius: 8px;
        overflow: hidden;
    }
    
    .water-fill {
        position: absolute;
        bottom: 0;
        width: 100%;
        background: linear-gradient(180deg, #3b82f6aa 0%, #1e3a8a 100%);
        transition: height 0.5s ease-out;
        border-top: 2px solid #60a5fa;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    </style>
""", unsafe_allow_html=True)

# --- Initialization ---
if 'water_level' not in st.session_state:
    st.session_state.water_level = 30.0
if 'logs' not in st.session_state:
    st.session_state.logs = []
if 'is_running' not in st.session_state:
    st.session_state.is_running = True

# --- Sidebar Controls ---
with st.sidebar:
    st.header("🎛️ Control Panel")
    rain_intensity = st.slider("Rain Intensity (mm/h)", 0, 100, 20)
    drain_power = st.slider("Drainage Power (x)", 0.0, 5.0, 1.0)
    
    if st.button("Reset System"):
        st.session_state.water_level = 30.0
        st.session_state.logs = []
        st.rerun()

# --- Logic Functions ---
def get_status(level):
    if level > 85: return "DANGER", "🔴", "#ef4444"
    if level > 65: return "WARNING", "🟠", "#f59e0b"
    if level > 45: return "CAUTION", "🟡", "#fbbf24"
    return "SAFE", "🟢", "#10b981"

# --- Main Dashboard Layout ---
header_col1, header_col2 = st.columns([2, 1])
with header_col1:
    st.markdown(f"## 💧 HydraGuard <span style='color:#3b82f6'>v2.4</span>", unsafe_allow_html=True)
    st.caption("AUTONOMOUS MONITORING UNIT | NEW YORK, NY")

with header_col2:
    status, icon, color = get_status(st.session_state.water_level)
    st.markdown(f"""
        <div style='text-align: right; padding: 10px; border: 1px solid {color}; border-radius: 5px; background: {color}22'>
            <span style='color: {color}; font-weight: bold;'>{icon} SYSTEM STATUS: {status}</span>
        </div>
    """, unsafe_allow_html=True)

col_viz, col_data = st.columns([2, 1])

# --- Placeholder Containers for Live Updates ---
with col_viz:
    viz_placeholder = st.empty()

with col_data:
    metric_placeholder = st.empty()
    log_placeholder = st.empty()

# --- Simulation Loop ---
while st.session_state.is_running:
    # 1. Update State
    drain_rate = (drain_power * 0.5) / 5
    rain_rate = rain_intensity / 50
    
    st.session_state.water_level += (rain_rate - drain_rate)
    st.session_state.water_level = max(0, min(100, st.session_state.water_level))
    
    # 2. Update Logs (if status changes)
    current_status, _, _ = get_status(st.session_state.water_level)
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    if not st.session_state.logs or st.session_state.logs[0]['level'] != current_status:
        st.session_state.logs.insert(0, {
            "time": timestamp,
            "level": current_status,
            "msg": f"Level detected at {st.session_state.water_level:.1f}%"
        })
        st.session_state.logs = st.session_state.logs[:10] # Keep last 10

    # 3. Render Visualization
    viz_placeholder.markdown(f"""
        <div class="water-tank">
            <div class="water-fill" style="height: {st.session_state.water_level}%;">
                <span style="font-size: 3rem; font-weight: 800; opacity: 0.3;">{st.session_state.water_level:.0f}%</span>
            </div>
            <div style="position: absolute; top: 10px; left: 10px; font-size: 0.7rem; color: #555;">
                100% - FLOOD LIMIT<br>---<br>80%<br>---<br>60%<br>---<br>40%<br>---<br>20%<br>---<br>0% - DRY
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 4. Render Metrics
    with metric_placeholder.container():
        m1, m2 = st.columns(2)
        m1.metric("Rainfall", f"{rain_intensity} mm/h")
        m2.metric("Drainage", f"{drain_power * 0.5:.1f} L/s")

    # 5. Render Logs
    log_html = "".join([
        f"<div style='margin-bottom: 5px;'><span style='color:#666'>[{l['time']}]</span> "
        f"<span style='color:#3b82f6'>[{l['level']}]</span> {l['msg']}</div>" 
        for l in st.session_state.logs
    ])
    log_placeholder.markdown(f"""
        <div class="log-container">
            <div style="font-weight:bold; border-bottom:1px solid #27272a; margin-bottom:10px; padding-bottom:5px;">SYSTEM TELEMETRY</div>
            {log_html}
        </div>
    """, unsafe_allow_html=True)

    time.sleep(0.1) # Frequency of updates