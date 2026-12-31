
import streamlit as st
import pandas as pd
import plotly.express as px

# ==============================
# CHART THEME
# ==============================

px.defaults.template = "plotly_white"

px.defaults.color_discrete_sequence = [
    "#52796F",
    "#84A98C",
    "#A3B18A",
    "#B7B7A4",
    "#6D597A"
]

# Page configuration
st.set_page_config(
    page_title="Wellness Dashboard",
    page_icon="🌿",
    layout="wide"
)

# ==============================
# CUSTOM DASHBOARD STYLING
# ==============================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7F2;
}

[data-testid="stSidebar"] {
    background-color: #DCE8DC;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #254D3C;
}

[data-testid="stSidebar"] p {
    color: #52665A;
}

h1, h2, h3 {
    color: #254D3C;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #E1E8DF;
}

/* Chart containers */
div[data-testid="stPlotlyChart"] {
    background-color: white;
    padding: 12px;
    border-radius: 16px;
    border: 1px solid #E1E8DF;
}

</style>
""", unsafe_allow_html=True)


# Load original dataset
df = pd.read_csv(
    "data/PJ2_Emily_Park_wellness_2025.csv"
)

# Create a copy for cleaning
df_clean = df.copy()

# Convert date column
df_clean["date"] = pd.to_datetime(
    df_clean["date"],
    format="%d-%m-%Y",
    errors="coerce"
)
# Check invalid dates
invalid_dates = df_clean["date"].isna().sum()

if invalid_dates > 0:
    st.warning(f"{invalid_dates} invalid or missing dates found.")
# Handle missing exercise types
df_clean["exercise_type"] = (
    df_clean["exercise_type"]
    .fillna("Not recorded")
)

# Dashboard heading
st.title("🌿 Wellness Dashboard")

st.write(
    "Welcome to your personal wellness analytics dashboard!"
)


# ==============================
# INTERACTIVE DATE FILTER
# ==============================

st.sidebar.title("🌿 Wellness Hub")

st.sidebar.caption(
    "Your personal health & lifestyle insights"
)

st.sidebar.divider()
st.sidebar.header("Dashboard Filters")

min_date = df_clean["date"].min().date()
max_date = df_clean["date"].max().date()

# Reset function
def reset_date_filter():
    st.session_state["date_range"] = (min_date, max_date)

# Date selector
selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_range"
)

# Filter dataset
if len(selected_dates) == 2:
    start_date, end_date = selected_dates

    filtered_df = df_clean[
        (df_clean["date"].dt.date >= start_date) &
        (df_clean["date"].dt.date <= end_date)
    ]
else:
    filtered_df = df_clean.copy()

# Display selected records
st.sidebar.success(
    f"{len(filtered_df)} records selected"
)

# Reset button
st.sidebar.button(
    "Reset Date Filter",
    on_click=reset_date_filter
)

# Display selected date range
if len(selected_dates) == 2:
    st.caption(
        f"📅 Showing data from {start_date.strftime('%d %b %Y')} "
        f"to {end_date.strftime('%d %b %Y')}"
    )

# ==============================
# WELLNESS KPI CARDS
# ==============================

st.header("Your Wellness at a Glance")

# Calculate averages
avg_steps = filtered_df["steps"].mean()
avg_sleep = filtered_df["sleep_hours"].mean()
avg_calories = filtered_df["calories_burned"].mean()
avg_water = filtered_df["water_liters"].mean()

# Handle missing average values
avg_steps = 0 if pd.isna(avg_steps) else avg_steps
avg_sleep = 0 if pd.isna(avg_sleep) else avg_sleep
avg_calories = 0 if pd.isna(avg_calories) else avg_calories
avg_water = 0 if pd.isna(avg_water) else avg_water

# Create four columns
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="👣 Average Steps",
        value=f"{avg_steps:,.0f}",
        help="Average number of steps recorded per day."
    )

with col2:
    st.metric(
        label="🌙 Average Sleep",
        value=f"{avg_sleep:.1f} hrs",
        help="Average sleep duration per day."
    )

with col3:
    st.metric(
        label="🔥 Calories Burned",
        value=f"{avg_calories:,.0f} kcal",
        help="Average calories burned per day."
    )

with col4:
    st.metric(
        label="💧 Water Intake",
        value=f"{avg_water:.1f} L",
        help="Average daily water consumption."
    )
# ==============================
# ACTIVITY TRENDS
# ==============================

st.header("📊 Activity Trends")

st.subheader("Daily Steps Throughout the Year")

# Sort data by date
activity_df = filtered_df.sort_values("date")

# Create line chart
fig_steps = px.line(
    activity_df,
    x="date",
    y="steps",
    title="Daily Step Count",
    labels={
        "date": "Date",
        "steps": "Number of Steps"
    }
)

# Customize chart appearance
fig_steps.update_traces(
    line=dict(
        color="#52796F",
        width=2
    ),
    mode="lines+markers",
    marker=dict(size=4)
)


fig_steps.update_layout(
    template="plotly_white",
    height=400,
    hovermode="x unified"
)

# Display chart
st.plotly_chart(
    fig_steps,
    use_container_width=True
)


# ==============================
# EXERCISE ANALYSIS
# ==============================

st.subheader("Weekly Exercise Activity")

# Calculate average exercise minutes by day
exercise_data = filtered_df.groupby(
    "day_of_week"
)["exercise_minutes"].mean().reindex([
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]).fillna(0)

# Create bar chart
fig_exercise = px.bar(
    x=exercise_data.index,
    y=exercise_data.values,
    labels={
        "x": "Day of the Week",
        "y": "Average Exercise Minutes"
    },
   title="Average Exercise Minutes by Weekday"
)

# Customize chart
fig_exercise.update_traces(
    marker_color="#84A98C",
    texttemplate="%{y:.1f}",
    textposition="outside"
)

fig_exercise.update_layout(
    template="plotly_white",
    height=400
)

# Display chart
st.plotly_chart(
    fig_exercise,
    use_container_width=True
)


# ==============================
# SLEEP ANALYSIS
# ==============================

st.header("🌙 Sleep Analysis")
sleep_col1, sleep_col2 = st.columns(2)



# Calculate average sleep hours
sleep_data = filtered_df.groupby(
    "day_of_week"
)["sleep_hours"].mean().reindex([
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]).fillna(0)

# Create bar chart
fig_sleep = px.bar(
    x=sleep_data.index,
    y=sleep_data.values,
    labels={
        "x": "Day of the Week",
        "y": "Average Sleep (Hours)"
    },
    title="Average Sleep Duration"
)

# Customize chart
fig_sleep.update_traces(
    marker_color="#8E91C8"
)

fig_sleep.update_layout(
    template="plotly_white",
    height=400
)

# Display chart
with sleep_col1:
    st.subheader("Average Sleep Duration by Weekday")
    st.plotly_chart(
        fig_sleep,
        use_container_width=True
    )



# Create sleep score line chart
fig_sleep_score = px.line(
    filtered_df.sort_values("date"),
    x="date",
    y="sleep_score",
    labels={
        "date": "Date",
        "sleep_score": "Sleep Score"
    },
    title="Daily Sleep Score Trend"
)

fig_sleep_score.update_traces(
    line=dict(
        color="#8E91C8",
        width=2
    ),
    mode="lines+markers",
    marker=dict(size=4)
)


fig_sleep_score.update_layout(
    template="plotly_white",
    height=400,
    hovermode="x unified"
)

with sleep_col2:
    st.subheader("Sleep Score Throughout the Year")
    st.plotly_chart(
        fig_sleep_score,
        use_container_width=True
    )


# ==============================
# STRESS & MOOD ANALYSIS
# ==============================

st.header("🧠 Stress & Mood Analysis")
stress_col1, stress_col2 = st.columns(2)


# Create scatter plot
fig_mood = px.scatter(
    filtered_df,
    x="stress_score",
    y="mood_1to5",
    labels={
        "stress_score": "Stress Score",
        "mood_1to5": "Mood Rating (1-5)"
    },
    title="Stress Level vs Mood",
    opacity=0.7
)

fig_mood.update_traces(
    marker=dict(
        color="#52796F",
        size=9
    ),
    hovertemplate=(
        "Stress Score: %{x}<br>"
        "Mood Rating: %{y}"
        "<extra></extra>"
    )
)


fig_mood.update_layout(
    template="plotly_white",
    height=400
)

with stress_col1:
    st.subheader("Relationship Between Stress and Mood")
    st.plotly_chart(
        fig_mood,
        use_container_width=True
    )




# Create histogram
fig_stress = px.histogram(
    filtered_df,
    x="stress_score",
    nbins=15,
    title="How Frequently Do Different Stress Levels Occur?",
    labels={
        "stress_score": "Stress Score",
        "count": "Number of Days"
    }
)

fig_stress.update_traces(
    marker_color="#C08497"
)

fig_stress.update_layout(
    template="plotly_white",
    height=400
)

with stress_col2:
    st.subheader("Distribution of Stress Levels")
    st.plotly_chart(
        fig_stress,
        use_container_width=True
    )

# ==============================
# DATASET OVERVIEW
# ==============================

st.header("📋 Dataset Overview")

st.caption(
    "A quick summary of the currently selected wellness data."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Selected Records",
        len(filtered_df)
    )

with col2:
    st.metric(
        "Total Columns",
        len(filtered_df.columns)
    )

with col3:
    st.metric(
        "Duplicate Rows",
        filtered_df.duplicated().sum(),
        help="Number of completely duplicated rows in the selected data."
    )

# ==============================
# DATA QUALITY REPORT
# ==============================

st.header("🔍 Data Quality Report")

st.caption(
    "Checking missing values and overall data quality."
)

st.subheader("Missing Values After Cleaning")
# Calculate missing values
missing_values = df_clean.isnull().sum()
total_missing = missing_values.sum()

st.metric(
    "Total Missing Values",
    total_missing
)
# Create missing value report
missing_report = pd.DataFrame({
    "Missing Values": missing_values,
    "Missing Percentage": (
        missing_values / len(df_clean) * 100
    ).round(2)
})

# Display only columns with missing values
missing_report = missing_report[
    missing_report["Missing Values"] > 0
]

st.dataframe(
    missing_report,
    use_container_width=True,
    hide_index=False
)
# Display cleaned data
st.header("Cleaned Wellness Dataset")

st.dataframe(
    filtered_df,
    use_container_width=True,
    height=400,
    hide_index=True
)
# Download filtered dataset
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Wellness Data",
    data=csv,
    file_name="filtered_wellness_data.csv",
    mime="text/csv"
)
# ==============================
# WELLNESS INSIGHTS
# ==============================

st.header("💡 Wellness Insights")

st.caption(
    "Simple observations based on your selected data. "
    "Thresholds are illustrative dashboard benchmarks."
)

insight_col1, insight_col2 = st.columns(2)

with insight_col1:
    if avg_sleep >= 7:
        st.success("Your average sleep duration is 7 hours or more.")
    else:
        st.info("Your average sleep duration is below 7 hours.")

with insight_col2:
    if avg_steps >= 8000:
        st.success("Your average daily steps are 8,000 or more.")
    else:
        st.info("Your average daily steps are below 8,000.")

# ==============================
# FOOTER
# ==============================

st.divider()

st.markdown(
    """
    <div style="text-align: center; color: #718078; padding: 15px;">
        🌿 Wellness Analytics Dashboard
        <br>
        Built with Python, Streamlit & Plotly
        <br>
        <small>Data-driven insights for a healthier lifestyle.</small>
    </div>
    """,
    unsafe_allow_html=True
)