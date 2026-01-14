import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from datetime import datetime, timedelta
import time

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Admin | Smart Attendance",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for "Enterprise Look"
st.markdown("""
<style>
    .metric-card {
        background-color: #0E1117;
        border: 1px solid #303030;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
    }
    .stDataFrame { border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

# --- DATABASE CONNECTION ---
db_url = "sqlite:///./attendance.db"
engine = create_engine(db_url)

def load_data():
    try:
        # Load logs
        query = "SELECT * FROM attendance_logs"
        df = pd.read_sql(query, engine)
        
        # Convert timestamp to datetime
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['date'] = df['timestamp'].dt.date
            df['hour'] = df['timestamp'].dt.hour
            df['day_name'] = df['timestamp'].dt.day_name()
        return df
    except Exception as e:
        st.error(f"Database Error: {e}")
        return pd.DataFrame()

# --- SIDEBAR FILTERS ---
st.sidebar.header("🎛️ Control Panel")
auto_refresh = st.sidebar.checkbox("Enable Live Refresh (5s)", value=False)

st.sidebar.subheader("📅 Date Filter")
filter_option = st.sidebar.radio("Timeframe:", ["Today", "Last 7 Days", "All Time"])

# --- MAIN DATA LOADING ---
df = load_data()

# Apply Filters
if not df.empty:
    if filter_option == "Today":
        today = datetime.now().date()
        df = df[df['date'] == today]
    elif filter_option == "Last 7 Days":
        seven_days_ago = datetime.now().date() - timedelta(days=7)
        df = df[df['date'] >= seven_days_ago]

# --- DASHBOARD HEADER ---
st.title("🛡️ Command Center: Face Attendance")
st.markdown(f"**Status:** System Online | **Active Users:** {df['user_id'].nunique() if not df.empty else 0}")
st.divider()

if df.empty:
    st.warning("⚠️ No attendance data found for this timeframe. Please run the API to generate logs.")
else:
    # --- KPI ROW (Key Performance Indicators) ---
    c1, c2, c3, c4 = st.columns(4)
    
    total_scans = len(df)
    unique_people = df['user_id'].nunique()
    late_scans = len(df[df['status'] == 'Late'])
    on_time_pct = ((total_scans - late_scans) / total_scans * 100) if total_scans > 0 else 0

    c1.metric("📸 Total Scans", total_scans, "+Live")
    c2.metric("👥 Active Personnel", unique_people)
    c3.metric("⚠️ Late Arrivals", late_scans, delta_color="inverse")
    c4.metric("✅ On-Time Rate", f"{on_time_pct:.1f}%")

    st.divider()

    # --- ADVANCED ANALYTICS ---
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("📈 Attendance Trends")
        # Time Series Chart
        daily_counts = df.groupby('date').size().reset_index(name='counts')
        fig_line = px.line(daily_counts, x='date', y='counts', markers=True, 
                           title="Daily Traffic", template="plotly_dark")
        fig_line.update_traces(line_color='#00CC96', line_width=3)
        st.plotly_chart(fig_line, use_container_width=True)

    with col_right:
        st.subheader("🥧 Status Distribution")
        # Donut Chart
        status_counts = df['status'].value_counts()
        fig_pie = px.pie(values=status_counts.values, names=status_counts.index, hole=0.5,
                         color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig_pie, use_container_width=True)

    # --- ACTIVITY HEATMAP ---
    st.subheader("🔥 Activity Heatmap (Peak Hours)")
    hourly_counts = df.groupby('hour').size().reset_index(name='counts')
    fig_bar = px.bar(hourly_counts, x='hour', y='counts', 
                     color='counts', color_continuous_scale='Viridis',
                     labels={'hour': 'Hour of Day', 'counts': 'Number of Scans'})
    st.plotly_chart(fig_bar, use_container_width=True)

    # --- RECENT LOGS TABLE ---
    st.subheader("📋 Live Security Logs")
    
    # Styled Table
    df_display = df[['id', 'user_id', 'status', 'liveness_score', 'timestamp']].sort_values(by='timestamp', ascending=False)
    
    # Highlight "Late" rows
    def highlight_late(val):
        color = 'red' if val == 'Late' else 'green'
        return f'color: {color}'

    st.dataframe(
        df_display.style.map(highlight_late, subset=['status']),
        use_container_width=True,
        height=300
    )

    # CSV Export
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download Report", csv, "attendance_report.csv", "text/csv")

# --- AUTO REFRESH LOGIC ---
if auto_refresh:
    time.sleep(5)
    st.rerun()