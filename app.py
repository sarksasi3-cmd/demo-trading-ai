import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from trading_engine import TradingEngine
import time
import datetime

# Page Config
st.set_page_config(
    page_title="TradePilot AI - Python",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State for the Engine
if 'engine' not in st.session_state:
    st.session_state.engine = TradingEngine()

engine = st.session_state.engine

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        font-weight: bold;
    }
    .metric-card {
        background-color: #1e1e1e;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #333;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Sidebar: Settings ---
st.sidebar.title("⚙️ Bot Settings")

st.sidebar.subheader("Strategy: EMA Crossover")
fast_ema = st.sidebar.number_input("Fast EMA Period", value=9, min_value=1)
slow_ema = st.sidebar.number_input("Slow EMA Period", value=21, min_value=1)

st.sidebar.subheader("Risk Management")
daily_goal = st.sidebar.number_input("Daily Profit Goal ($)", value=500.0, step=50.0)
max_loss = st.sidebar.number_input("Max Daily Loss ($)", value=-200.0, step=50.0)
engine.daily_goal = daily_goal
engine.max_loss = max_loss

st.sidebar.subheader("Time Filters")
start_time = st.sidebar.time_input("Start Time", value=datetime.time(9, 30))
end_time = st.sidebar.time_input("End Time", value=datetime.time(16, 0))

st.sidebar.markdown("---")
st.sidebar.info("TradePilot AI - Python Edition\nv1.0.0")

# --- Main Content ---
st.title("🚀 TradePilot AI Dashboard")

# Top Metrics Row
col1, col2, col3, col4 = st.columns(4)

status_color = "green" if engine.is_running else "red"
status_text = "RUNNING" if engine.is_running else "STOPPED"

with col1:
    st.markdown(f'<div class="metric-card"><h3>Status</h3><h2 style="color:{status_color};">{status_text}</h2></div>', unsafe_allow_html=True)

with col2:
    st.markdown(f'<div class="metric-card"><h3>PnL</h3><h2 style="color:{"green" if engine.pnl >= 0 else "red"};">${engine.pnl:.2f}</h2></div>', unsafe_allow_html=True)

with col3:
    st.markdown(f'<div class="metric-card"><h3>Balance</h3><h2>${engine.balance:.2f}</h2></div>', unsafe_allow_html=True)

with col4:
    st.markdown(f'<div class="metric-card"><h3>Positions</h3><h2>{len(engine.positions)}</h2></div>', unsafe_allow_html=True)

st.markdown("---")

# Chart and Controls Layout
c_col1, c_col2 = st.columns([3, 1])

with c_col1:
    st.subheader("Live Market Data (Simulated)")
    
    # Generate Mock Data
    if 'data' not in st.session_state:
        # Create a longer history for indicators to work
        dates = pd.date_range(start=datetime.datetime.now() - datetime.timedelta(minutes=100), periods=100, freq='1min')
        prices = [100 + i + (i%5)*(-1)**i for i in range(100)]
        st.session_state.data = pd.DataFrame({'time': dates, 'price': prices})
        
    # Simulate new data point on rerun (simple simulation)
    last_time = st.session_state.data.iloc[-1]['time']
    new_time = last_time + datetime.timedelta(minutes=1)
    last_price = st.session_state.data.iloc[-1]['price']
    import random
    change = random.uniform(-0.5, 0.5)
    new_price = last_price + change
    
    new_row = pd.DataFrame({'time': [new_time], 'price': [new_price]})
    st.session_state.data = pd.concat([st.session_state.data, new_row]).tail(100) # Keep last 100
    
    df = st.session_state.data.copy()
    
    # Calculate Indicators
    df = engine.calculate_indicators(df, fast_ema, slow_ema)
    
    # Check for Signals (Auto-Trade)
    if engine.is_running:
        signal = engine.check_strategy_signal(df)
        if signal:
            msg = engine.place_trade("SIM", signal, df.iloc[-1]['price'])
            st.toast(msg, icon="🤖")

    # Plotting
    fig = go.Figure()
    
    # Candle/Line
    fig.add_trace(go.Scatter(x=df['time'], y=df['price'], mode='lines', name='Price', line=dict(color='white')))
    
    # EMAs
    fig.add_trace(go.Scatter(x=df['time'], y=df['EMA_Fast'], mode='lines', name=f'EMA {fast_ema}', line=dict(color='cyan')))
    fig.add_trace(go.Scatter(x=df['time'], y=df['EMA_Slow'], mode='lines', name=f'EMA {slow_ema}', line=dict(color='orange')))

    fig.update_layout(height=500, margin=dict(l=0, r=0, t=0, b=0), template="plotly_dark", legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01))
    st.plotly_chart(fig, use_container_width=True)

with c_col2:
    st.subheader("Chart Trader")
    
    # Bot Controls
    if engine.is_running:
        if st.button("🛑 STOP BOT", type="primary"):
            engine.stop()
            st.rerun()
    else:
        if st.button("▶️ START BOT", type="primary"):
            engine.start()
            st.rerun()
            
    st.markdown("---")
    
    # Manual Controls
    st.write("**Manual Entry**")
    col_buy, col_sell = st.columns(2)
    with col_buy:
        if st.button("BUY MKT", type="secondary"):
            msg = engine.place_trade("SIM", "BUY", 105.0) # Mock price
            st.toast(msg, icon="✅")
    with col_sell:
        if st.button("SELL MKT", type="secondary"):
            msg = engine.place_trade("SIM", "SELL", 105.0)
            st.toast(msg, icon="🔻")
            
    st.markdown("---")
    if st.button("CLOSE ALL POSITIONS"):
        engine.positions = []
        st.toast("All positions closed!", icon="⚠️")
        st.rerun()

# --- Logs ---
st.subheader("Trade Log")
if engine.trade_log:
    st.dataframe(pd.DataFrame(engine.trade_log))
else:
    st.info("No trades executed yet.")

# Auto-refresh logic (simple loop for demo, in real app use st.empty or streams)
# time.sleep(1)
# st.rerun()
