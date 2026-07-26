"""Decision dashboard for the Hillstrom experiment outputs."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "reports" / "metrics"

st.set_page_config(page_title="Experiment decision dashboard", layout="wide")
st.title("Product experimentation and customer analytics")
st.caption("Randomized Hillstrom email experiment — intent-to-treat results")

itt = pd.read_csv(METRICS / "itt_results.csv")
arms = pd.read_csv(METRICS / "arm_summary.csv")
segments = pd.read_csv(METRICS / "heterogeneous_effects.csv")

mens_spend = itt[(itt.metric == "spend") & (itt.treatment == "Mens E-Mail")].iloc[0]
mens_conversion = itt[
    (itt.metric == "conversion") & (itt.treatment == "Mens E-Mail")
].iloc[0]

first, second, third = st.columns(3)
first.metric("Recommended campaign", "Men's email")
second.metric("Incremental spend / assignment", f"${mens_spend.absolute_effect:.2f}")
third.metric("Incremental conversion", f"{mens_conversion.absolute_effect:.2%}")

st.subheader("Economic operating policy")
audience = st.slider("Eligible assignments", 10_000, 1_000_000, 100_000, 10_000)
margin = st.slider("Gross margin on spend", 0.0, 1.0, 0.40, 0.05)
email_cost = st.slider("Cost per assignment", 0.0, 1.0, 0.05, 0.01)
expected_spend = audience * mens_spend.absolute_effect
expected_contribution = audience * (mens_spend.absolute_effect * margin - email_cost)
left, right = st.columns(2)
left.metric("Expected incremental gross spend", f"${expected_spend:,.0f}")
right.metric("Expected incremental contribution", f"${expected_contribution:,.0f}")
if expected_contribution > 0:
    st.success("The men's campaign clears the selected economic threshold.")
else:
    st.warning("No email clears the selected economic threshold.")

st.subheader("Observed outcomes by randomized arm")
metric = st.selectbox(
    "Outcome",
    ["mean_spend", "conversion_rate", "visit_rate"],
    format_func=lambda value: value.replace("_", " ").title(),
)
figure = px.bar(
    arms,
    x="exposure",
    y=metric,
    color="exposure",
    labels={"exposure": "Randomized assignment", metric: metric.replace("_", " ")},
)
st.plotly_chart(figure, use_container_width=True)

st.subheader("Exploratory heterogeneous effects")
segment_name = st.selectbox("Pre-treatment segment", sorted(segments.segment.unique()))
view = segments[segments.segment == segment_name]
segment_figure = px.bar(
    view,
    x="level",
    y="absolute_effect",
    color="treatment",
    barmode="group",
    error_y=view.ci_upper - view.absolute_effect,
    error_y_minus=view.absolute_effect - view.ci_lower,
    labels={"absolute_effect": "Incremental spend versus no email"},
)
st.plotly_chart(segment_figure, use_container_width=True)
st.info(
    "Segment effects are hypothesis-generating. The recommended production policy uses the "
    "global randomized result until personalization is confirmed in a new experiment."
)
