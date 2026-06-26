import streamlit as st
import pandas as pd
import altair as alt
import os
import json

st.set_page_config(
    page_title="Corporate Relocation AQI Analyzer",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .reportview-container {
        background: #f0f2f6;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
    }
    h1 {
        color: #2c3e50;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    daily_path = os.path.join("data", "processed", "daily_aqi_data.csv")
    hourly_path = os.path.join("data", "processed", "hourly_aqi_data.csv")
    val_path = os.path.join("data", "processed", "validation_report.json")
    
    if not os.path.exists(daily_path):
        return None, None, None
        
    daily_df = pd.read_csv(daily_path)
    daily_df['date'] = pd.to_datetime(daily_df['date'])
    
    hourly_df = pd.read_csv(hourly_path)
    hourly_df['timestamp'] = pd.to_datetime(hourly_df['timestamp'])
    
    with open(val_path, 'r') as f:
        val_report = json.load(f)
        
    return daily_df, hourly_df, val_report

st.title("🏢 Tech Hub Relocation AQI Analyzer")
st.markdown("""
**Executive Corporate Real Estate Dashboard - Phase 2**
Analyze the Air Quality Index (AQI) and Weather across major Indian Tech Hubs. 
This dashboard projects **Work-From-Home (WFH) Mandates** and estimates **Financial Losses** due to employee productivity drops and healthcare premiums.
""")

daily_df, hourly_df, val_report = load_data()

if daily_df is None:
    st.error("Data not found! Please run `python etl.py` first to generate the dataset.")
    st.stop()

st.sidebar.header("Filter Analytics")
selected_cities = st.sidebar.multiselect(
    "Select Tech Hubs",
    options=daily_df['city'].unique(),
    default=daily_df['city'].unique()
)

date_range = st.sidebar.date_input(
    "Select Date Range",
    [daily_df['date'].min(), daily_df['date'].max()],
    min_value=daily_df['date'].min(),
    max_value=daily_df['date'].max()
)

if not selected_cities or len(date_range) != 2:
    st.warning("Please select at least one city and a valid date range.")
    st.stop()

mask = (daily_df['city'].isin(selected_cities)) & (daily_df['date'] >= pd.to_datetime(date_range[0])) & (daily_df['date'] <= pd.to_datetime(date_range[1]))
filtered_daily = daily_df.loc[mask]

# KPIs
st.markdown("### Executive Summary (Selected Period)")
col1, col2, col3, col4 = st.columns(4)

total_financial_loss = filtered_daily['financial_impact'].sum()
total_wfh_days = filtered_daily['wfh_mandate'].sum()
avg_aqi = filtered_daily.groupby('city')['us_aqi'].mean().reset_index()
most_polluted = avg_aqi.loc[avg_aqi['us_aqi'].idxmax()]

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <h3>Estimated Loss (per 1k emp)</h3>
        <h2 style='color: #e74c3c;'>₹{total_financial_loss:,.0f}</h2>
        <p>Due to AQI health/productivity hits</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <h3>Mandatory WFH Days</h3>
        <h2 style='color: #e67e22;'>{total_wfh_days} Days</h2>
        <p>Across all selected hubs</p>
    </div>
    """, unsafe_allow_html=True)
    
with col3:
    st.markdown(f"""
    <div class="metric-card">
        <h3>Highest Risk Hub</h3>
        <h2 style='color: #8e44ad;'>{most_polluted['city']}</h2>
        <p>Avg AQI: {most_polluted['us_aqi']:.1f}</p>
    </div>
    """, unsafe_allow_html=True)
    
with col4:
    overall_avg = filtered_daily['us_aqi'].mean()
    st.markdown(f"""
    <div class="metric-card">
        <h3>Overall Average AQI</h3>
        <h2 style='color: #2980b9;'>{overall_avg:.1f}</h2>
        <p>Across selected timeframe</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Visualizations
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.subheader("Corporate Misery Index Over Time")
    st.markdown("*(Composite score of Heat + Pollution)*")
    line_chart = alt.Chart(filtered_daily).mark_line().encode(
        x='date:T',
        y='misery_index:Q',
        color='city:N',
        tooltip=['city', 'date', 'misery_index', 'us_aqi', 'temperature']
    ).interactive()
    st.altair_chart(line_chart, use_container_width=True)

with col_chart2:
    st.subheader("Financial Impact by Hub")
    st.markdown("*(Estimated Loss per 1,000 Employees)*")
    bar_chart = alt.Chart(filtered_daily).mark_bar().encode(
        x=alt.X('city:N', sort='-y'),
        y='sum(financial_impact):Q',
        color='city:N',
        tooltip=['city', 'sum(financial_impact)']
    )
    st.altair_chart(bar_chart, use_container_width=True)

st.markdown("### WFH Mandates & Risk Categorization")
risk_chart = alt.Chart(filtered_daily).mark_rect().encode(
    x='date:T',
    y='city:N',
    color=alt.Color('risk_category:N', scale=alt.Scale(
        domain=['Good', 'Moderate', 'Unhealthy for Sensitive Groups', 'Unhealthy', 'Very Unhealthy', 'Hazardous'],
        range=['#2ecc71', '#f1c40f', '#f39c12', '#e67e22', '#e74c3c', '#8e44ad']
    )),
    tooltip=['city', 'date', 'us_aqi', 'risk_category', 'wfh_mandate']
).properties(height=200)
st.altair_chart(risk_chart, use_container_width=True)


# Data Quality Section
st.markdown("---")
with st.expander("🔍 Data Engineering & Quality Report"):
    st.markdown("Transparency in data engineering is critical for executive decision making.")
    st.write(f"**Total Files Processed:** {val_report['total_files']}")
    st.write(f"**Valid Files:** {val_report['valid_files']}")
    
    if val_report['errors']:
        st.error("Validation Errors Found:")
        for error in val_report['errors']:
            st.write(f"- {error}")
    else:
        st.success("No strict validation errors found during ETL extraction.")
        
    if val_report['warnings']:
        st.warning("Data Warnings (e.g., Missing Sensor Data):")
        for warning in val_report['warnings']:
            st.write(f"- {warning}")
            
    st.markdown("### Processed Data Preview")
    st.dataframe(daily_df.head(10))
