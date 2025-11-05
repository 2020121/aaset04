# app.py
# ---------------------------------------------------------
# Investment Asset Class Analyzer (Robust import handling)
# ---------------------------------------------------------

import sys
from io import BytesIO

# Try imports and report missing modules clearly to the Streamlit UI
missing = []
try:
    import streamlit as st
except ModuleNotFoundError as e:
    missing.append(("streamlit", str(e)))
try:
    import pandas as pd
except ModuleNotFoundError as e:
    missing.append(("pandas", str(e)))
try:
    import plotly.express as px
except ModuleNotFoundError as e:
    missing.append(("plotly", str(e)))
# openpyxl is needed for Excel export
try:
    import openpyxl
except ModuleNotFoundError as e:
    missing.append(("openpyxl", str(e)))

# If any required modules are missing, show a user-friendly error and instructions
if missing:
    # If streamlit itself is missing we can't use st.* safely; print to stderr and exit.
    if any(name == "streamlit" for name, _ in missing):
        print("ERROR: streamlit is not installed. Install with: pip install streamlit", file=sys.stderr)
        sys.exit(1)
    import streamlit as st  # safe: streamlit is present if we reach here
    st.set_page_config(page_title="Investment Asset Class Analyzer", layout="wide")
    st.title("💼 Investment Asset Class Analyzer")
    st.error("The app is missing required Python packages.")
    st.markdown("**Missing packages detected:**")
    for name, err in missing:
        st.write(f"- **{name}** — `{err.split(':')[-1].strip()}`")
        st.code(f"pip install {name}")
    st.warning(
        "Install the missing packages in your environment (or add them to requirements.txt) "
        "and restart the app. Example:\n\n`pip install streamlit pandas plotly openpyxl`"
    )
    st.stop()

# All imports available below
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="Investment Asset Class Analyzer",
    layout="wide",
    page_icon="💼"
)

st.title("💼 Investment Asset Class Analyzer")
st.markdown("### FinTech Portfolio Advisory Platform")
st.markdown("---")

# ---------------------------------------------------------
# DATA LOGIC (unchanged)
# ---------------------------------------------------------
def get_data(profile):
    if profile == "Low Risk (Age 45–65)":
        data = {
            "Asset Class": [
                "Government Bonds", "Fixed Deposits", "REITs",
                "Blue-chip Dividend Stocks", "Index Funds"
            ],
            "Risk (%)": [6, 5, 8, 9, 7],
            "Expected Annual Reward (%)": [7, 6, 8, 8, 7],
            "Time Horizon (Years)": [5, 3, 6, 7, 5],
            "Suggested Allocation (%)": [40, 25, 10, 15, 10]
        }

    elif profile == "Mid Risk (Age 30–45)":
        data = {
            "Asset Class": [
                "Mutual Funds (Hybrid)", "Corporate Bonds", "ETFs",
                "Gold ETFs", "Growth Stocks"
            ],
            "Risk (%)": [15, 12, 14, 13, 18],
            "Expected Annual Reward (%)": [12, 10, 11, 10, 14],
            "Time Horizon (Years)": [7, 6, 8, 7, 10],
            "Suggested Allocation (%)": [35, 15, 25, 10, 15]
        }

    elif profile == "High Risk (Age 20–30)":
        data = {
            "Asset Class": [
                "Cryptocurrencies", "Small-Cap Stocks", "Tech Startups",
                "Venture Funds", "Thematic ETFs"
            ],
            "Risk (%)": [45, 40, 50, 48, 35],
            "Expected Annual Reward (%)": [25, 22, 35, 30, 20],
            "Time Horizon (Years)": [15, 12, 20, 18, 10],
            "Suggested Allocation (%)": [25, 30, 15, 10, 20]
        }

    else:
        data = {}
    return pd.DataFrame(data)


# ---------------------------------------------------------
# SIDEBAR CONFIG
# ---------------------------------------------------------
st.sidebar.header("📊 Select Investor Profile")
profile = st.sidebar.radio(
    "Choose your Risk Profile:",
    ["Low Risk (Age 45–65)", "Mid Risk (Age 30–45)", "High Risk (Age 20–30)"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Tips:")
st.sidebar.info(
    "Use the selector above to view suitable asset classes "
    "based on your age and investment risk profile."
)

# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------
df = get_data(profile)

# ---------------------------------------------------------
# DISPLAY DATA
# ---------------------------------------------------------
st.subheader(f"Investment Portfolio for {profile}")
st.dataframe(df, use_container_width=True)

# ---------------------------------------------------------
# VISUALIZATIONS
# ---------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 📈 Allocation Distribution")
    fig_pie = px.pie(
        df,
        values="Suggested Allocation (%)",
        names="Asset Class",
        title="Suggested Allocation"
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col2:
    st.markdown("#### 📊 Risk vs Reward Comparison")
    fig_bar = px.bar(
        df.melt(id_vars="Asset Class", value_vars=["Risk (%)", "Expected Annual Reward (%)"]),
        x="Asset Class",
        y="value",
        color="variable",
        barmode="group",
        title="Risk vs Expected Reward"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ---------------------------------------------------------
# DOWNLOAD TO EXCEL (robust)
# ---------------------------------------------------------
st.markdown("### 📤 Export Portfolio Data to Excel")

def to_excel_bytes(df_in: pd.DataFrame) -> bytes:
    output = BytesIO()
    # Use context manager to ensure writer is closed
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df_in.to_excel(writer, index=False, sheet_name="Portfolio")
    output.seek(0)
    return output.read()

try:
    excel_data = to_excel_bytes(df)
    st.download_button(
        label="💾 Download Excel File",
        data=excel_data,
        file_name=f"{profile.replace(' ', '_')}_Portfolio.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
except Exception as e:
    st.error("Unable to prepare Excel file for download.")
    st.exception(e)

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:gray;'>"
    "Powered by <b>FinTech Insight Engine</b> | © 2025"
    "</p>",
    unsafe_allow_html=True
)
