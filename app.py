import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Funnel Analysis", layout="wide")

st.title("📊 User Journey Funnel Analysis Dashboard")

# ==============================
# 📂 DATA INPUT (Upload or Generate)
# ==============================

st.sidebar.header("⚙️ Data Options")

file = st.sidebar.file_uploader("Upload CSV")

if file:
    data = pd.read_csv(file)
else:
    st.sidebar.info("Using simulated dataset")

    np.random.seed(42)
    n = 8000

    data = pd.DataFrame({
        "user_id": range(1, n+1),
        "device": np.random.choice(["Mobile", "Desktop", "Tablet"], n, p=[0.6, 0.3, 0.1]),
        "location": np.random.choice(["India", "US", "UK", "Germany"], n),
        "traffic_source": np.random.choice(["Organic", "Ads", "Referral"], n),
        "visited": 1,
        "signed_up": np.random.binomial(1, 0.7, n),
    })

    data["added_to_cart"] = data["signed_up"] * np.random.binomial(1, 0.6, n)
    data["purchased"] = data["added_to_cart"] * np.random.binomial(1, 0.5, n)

# ==============================
# 🔍 FILTERS
# ==============================

st.sidebar.header("🔍 Filters")

device_filter = st.sidebar.multiselect("Device", data["device"].unique(), default=data["device"].unique())
location_filter = st.sidebar.multiselect("Location", data["location"].unique(), default=data["location"].unique())
traffic_filter = st.sidebar.multiselect("Traffic Source", data["traffic_source"].unique(), default=data["traffic_source"].unique())

filtered = data[
    (data["device"].isin(device_filter)) &
    (data["location"].isin(location_filter)) &
    (data["traffic_source"].isin(traffic_filter))
]

# ==============================
# 📊 FUNNEL CALCULATION
# ==============================

funnel = {
    "Visit": filtered["visited"].sum(),
    "Signup": filtered["signed_up"].sum(),
    "Add to Cart": filtered["added_to_cart"].sum(),
    "Purchase": filtered["purchased"].sum()
}

funnel_df = pd.DataFrame(list(funnel.items()), columns=["Stage", "Users"])
funnel_df["Drop"] = funnel_df["Users"].shift(1) - funnel_df["Users"]
funnel_df["Conversion %"] = funnel_df["Users"] / funnel_df["Users"].shift(1) * 100

# ==============================
# 📈 KPI METRICS
# ==============================

st.subheader("📌 Key Metrics")

col1, col2, col3 = st.columns(3)

col1.metric("Total Users", funnel["Visit"])
col2.metric("Total Purchases", funnel["Purchase"])
col3.metric("Conversion Rate", f"{round((funnel['Purchase']/funnel['Visit'])*100,2)}%")

# ==============================
# 📉 FUNNEL CHART
# ==============================

st.subheader("📉 Funnel Visualization")

fig, ax = plt.subplots()
ax.plot(funnel_df["Stage"], funnel_df["Users"], marker='o')
ax.set_ylabel("Users")
ax.set_title("User Funnel")
st.pyplot(fig)

# ==============================
# 🚨 LEAKAGE ANALYSIS
# ==============================

leak_stage = funnel_df.loc[funnel_df["Drop"].idxmax(), "Stage"]

st.subheader("🚨 Biggest Drop-Off Stage")
st.error(leak_stage)

# ==============================
# 💡 RECOMMENDATION ENGINE
# ==============================

def recommend(stage):
    if stage == "Signup":
        return "Simplify signup process, enable Google/OTP login"
    elif stage == "Add to Cart":
        return "Improve product UX, show offers, better pricing clarity"
    elif stage == "Purchase":
        return "Reduce checkout steps, add trust badges, improve payment UX"
    else:
        return "Improve landing page, CTA placement, page speed"

st.subheader("💡 Recommended Fix")
st.success(recommend(leak_stage))

# ==============================
# 📊 SEGMENT ANALYSIS
# ==============================

st.subheader("📊 Segment Funnel Analysis")

segment = st.selectbox("Select Segment", ["device", "location", "traffic_source"])

grouped = filtered.groupby(segment)[["visited","signed_up","added_to_cart","purchased"]].sum()

grouped["Visit → Signup %"] = grouped["signed_up"] / grouped["visited"] * 100
grouped["Signup → Cart %"] = grouped["added_to_cart"] / grouped["signed_up"] * 100
grouped["Cart → Purchase %"] = grouped["purchased"] / grouped["added_to_cart"] * 100

st.dataframe(grouped)

# ==============================
# 📌 RAW DATA VIEW
# ==============================

st.subheader("📄 Raw Data Preview")
st.dataframe(filtered.head(50))