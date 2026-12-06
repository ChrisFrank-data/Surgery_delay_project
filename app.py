import joblib
import pandas as pd
import plotly.express as px
import streamlit as st
from datetime import time, timedelta

st.set_page_config(page_title="Surgery Delay Predictor", layout="wide")

@st.cache_resource
def load_bundle():
    return joblib.load("delay_model.joblib")

@st.cache_data
def load_summary(name):
    return pd.read_json(f"summary/{name}.json")

bundle = load_bundle()
model = bundle["model"]
avg_len = bundle["avg_len"]
overall_median = bundle["overall_median"]

st.title("Surgery Delay Predictor")
st.caption("CSIS 4260, Group 19. Predicts the chance that a scheduled surgery is delayed.")

# ---------- Sidebar inputs ----------
st.sidebar.header("Select case details")
procedure = st.sidebar.selectbox("Procedure code", bundle["procedures"])
room = st.sidebar.selectbox("Operating room", bundle["rooms"])
weekday = st.sidebar.selectbox(
    "Weekday",
    ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
)
start = st.sidebar.slider(
    "Scheduled start time",
    min_value=time(0, 0), max_value=time(23, 45),
    value=time(7, 45), step=timedelta(minutes=15),
)
start_hour = start.hour + start.minute / 60
expected = avg_len.get(procedure, overall_median)

tab1, tab2 = st.tabs(["Prediction", "Explore the data"])

# ---------- Tab 1: live prediction ----------
with tab1:
    row = pd.DataFrame([{
        "Procedure Code": procedure,
        "Procedure Location": room,
        "Scheduled Weekday": weekday,
        "Start Hour": start_hour,
        "Is Weekend": int(weekday in ["Saturday", "Sunday"]),
        "Expected Duration": expected,
    }])
    prob = float(model.predict_proba(row)[0, 1])

    if prob < 0.30:
        level = "Low"
    elif prob < 0.60:
        level = "Medium"
    else:
        level = "High"

    c1, c2, c3 = st.columns(3)
    c1.metric("Delay probability", f"{prob:.0%}")
    c2.metric("Risk level", level)
    c3.metric("Typical procedure length", f"{expected:.0f} min")
    st.progress(prob)

    st.write(
        f"For **{procedure}** in **{room}** on **{weekday}** at **{start.strftime('%H:%M')}**, "
        f"the model estimates a **{prob:.0%}** chance of delay."
    )
    st.caption(
        "Model trained on one year of anonymized operating-room workflow data provided by "
        "Royal Columbian Hospital (RCH) for academic use. ROC-AUC about 0.85 on held-out cases. "
        "These are patterns in the data, not proof of cause. The underlying data is not published."
    )

# ---------- Tab 2: charts (aggregated summaries only) ----------
with tab2:
    st.subheader("Delay rate by weekday")
    st.plotly_chart(px.bar(load_summary("by_weekday"), x="Weekday", y="Delay rate",
                           hover_data=["Cases"]), width="stretch")

    st.subheader("Delay rate by start hour (hours with 30+ cases)")
    st.plotly_chart(px.bar(load_summary("by_hour"), x="Hour", y="Delay rate",
                           hover_data=["Cases"]), width="stretch")

    st.subheader("Delay rate by operating room")
    rooms = load_summary("by_room").sort_values("Delay rate")
    st.plotly_chart(px.bar(rooms, x="Room", y="Delay rate",
                           hover_data=["Cases"]), width="stretch")

st.sidebar.markdown("---")
st.sidebar.caption("Data: anonymized records from Royal Columbian Hospital (RCH), provided for academic use. Raw data is not published.")