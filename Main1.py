import streamlit as st
import pandas as pd
import time
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="HydraGuard | Manipur",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Custom Styling ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
    
    .main { background-color: #09090b; color: #fafafa; font-family: 'JetBrains Mono', monospace; }
    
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
        padding: 15px;
        font-size: 0.85rem;
        border-radius: 8px;
    }
    
    .water-tank {
        height: 450px;
        width: 100%;
        background: #111113;
        border: 2px solid #27272a;
        position: relative;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.5);
    }
    
    .water-fill {
        position: absolute;
        bottom: 0;
        width: 100%;
        background: linear-gradient(180deg, rgba(59, 130, 246, 0.6) 0%, rgba(30, 58, 138, 0.8) 100%);
        transition: height 0.3s ease-out;
        border-top: 2px solid #60a5fa;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .glitch-text {
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    </style>
""", unsafe_allow_html=True)

# --- Initialization ---
if 'water_level' not in st.session_state:
    st.session_state.water_level = 35.0
if 'logs' not in st.session_state:
    st.session_state.logs = []

# --- Sidebar Controls ---
with st.sidebar:
    st.header("⚙️ ENVIRONMENT")
    rain_intensity = st.slider("Rain Intensity (mm/h)", 0, 100, 15)
    drain_power = st.slider("Drainage Power", 0.0, 5.0, 1.2)
    
    st.divider()
    if st.button("Emergency Flush"):
        st.session_state.water_level = 10.0
        st.session_state.logs = []
        st.rerun()

# --- Logic Functions ---
def get_status(level):
    if level > 85: return "CRITICAL", "🔴", "#ef4444"
    if level > 65: return "WARNING", "🟠", "#f59e0b"
    if level > 45: return "CAUTION", "🟡", "#fbbf24"
    return "NOMINAL", "🟢", "#10b981"

# --- Main Dashboard Header ---
header_col1, header_col2 = st.columns([2, 1])
with header_col1:
    st.markdown(f"<h1 class='glitch-text'>💧 HydraGuard</h1>", unsafe_allow_html=True)
    st.caption("AUTONOMOUS GROUNDWATER MONITORING | REGION: MANIPUR, INDIA")

with header_col2:
    status, icon, color = get_status(st.session_state.water_level)
    st.markdown(f"""
        <div style='text-align: right; padding: 12px; border: 1px solid {color}44; border-radius: 8px; background: {color}11'>
            <span style='color: {color}; font-weight: bold; font-size: 0.9rem;'>{icon} SYSTEM: {status}</span>
        </div>
    """, unsafe_allow_html=True)

st.write("---")

col_viz, col_data = st.columns([1.8, 1])

# --- Live Placeholders ---
with col_viz:
    viz_placeholder = st.empty()

with col_data:
    metric_placeholder = st.empty()
    log_placeholder = st.empty()

# --- Simulation Loop ---
while True:
    # 1. Physics Simulation
    drain_rate = (drain_power * 0.4) / 4
    rain_rate = rain_intensity / 40
    
    st.session_state.water_level += (rain_rate - drain_rate)
    st.session_state.water_level = max(0, min(100, st.session_state.water_level))
    
    # 2. Telemetry Logs
    current_status, _, _ = get_status(st.session_state.water_level)
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    if not st.session_state.logs or st.session_state.logs[0]['level'] != current_status:
        st.session_state.logs.insert(0, {
            "time": timestamp,
            "level": current_status,
            "msg": f"Saturation shift: {st.session_state.water_level:.1f}%"
        })
        st.session_state.logs = st.session_state.logs[:12]

    # 3. Render Visualization (Central Tank)
    viz_placeholder.markdown(f"""
        <div class="water-tank">
            <div class="water-fill" style="height: {st.session_state.water_level}%;">
                <span style="font-size: 4rem; font-weight: 900; color: #ffffff22; user-select: none;">
                    {st.session_state.water_level:.0f}%
                </span>
            </div>
            <div style="position: absolute; top: 20px; left: 20px; font-size: 0.75rem; color: #444; font-weight:bold; line-height:2.5;">
                [MAX] 100% — FLOOD LIMIT<br>
                [HI ] 80% — ALERT ZONE<br>
                [MID] 60% — SATURATED<br>
                [LOW] 40% — CAUTION<br>
                [MIN] 20% — NOMINAL<br>
                [DRY] 0% — BASELINE
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 4. Render Live Metrics
    with metric_placeholder.container():
        m1, m2 = st.columns(2)
        m1.metric("Rainfall", f"{rain_intensity} mm/h", delta=f"{rain_rate:.2f}")
        m2.metric("Drainage", f"{drain_power * 0.5:.1f} L/s", delta=f"-{drain_rate:.2f}", delta_color="inverse")

    # 5. Render System Logs
    log_html = "".join([
        f"<div style='margin-bottom: 8px; border-left: 2px solid {color if l['level'] != 'NOMINAL' else '#333'}; padding-left: 10px;'>"
        f"<span style='color:#555; font-size: 0.7rem;'>{l['time']}</span><br>"
        f"<b style='color:#888'>[{l['level']}]</b> <span style='color:#bbb'>{l['msg']}</span></div>" 
        for l in st.session_state.logs
    ])
    log_placeholder.markdown(f"""
        <div class="log-container">
            <div style="font-size: 0.7rem; color: #3b82f6; margin-bottom: 10px; font-weight:bold;">> LIVE_TELEMETRY_FEED</div>
            {log_html}
        </div>
    """, unsafe_allow_html=True)

    time.sleep(0.1)