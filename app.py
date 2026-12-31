from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from pulseguard.demo import make_demo_recording
from pulseguard.io import load_ppgdalia_subject
from pulseguard.pipeline import analyze_recording

st.set_page_config(page_title="PulseGuard", page_icon="🫀", layout="wide")
st.title("PulseGuard")
st.caption("Motion-aware PPG quality assessment and cardiovascular signal analytics")
st.warning(
    "Research/engineering demonstration only. The quality score is heuristic and not clinically validated. "
    "Do not use this application for diagnosis or treatment decisions."
)

with st.sidebar:
    st.header("Analysis settings")
    window_seconds = st.selectbox("Analysis window (seconds)", [8, 10, 15, 30], index=0)
    step_seconds = st.selectbox("Window step (seconds)", [1, 2, 4, 8], index=1)
    threshold = st.slider("Heuristic quality threshold", 0.0, 1.0, 0.70, 0.05)
    mode = st.radio("Input", ["Synthetic demo", "PPG-DaLiA subject file (local path)"])
    subject_path = "data/raw/PPG-DaLiA/S1/S1.pkl"
    if mode == "PPG-DaLiA subject file (local path)":
        st.caption("Use only an official, trusted PPG-DaLiA pickle. Pickle files can execute code when loaded.")
        subject_path = st.text_input("Subject pickle path", subject_path)

recording = None
if mode == "Synthetic demo":
    recording = make_demo_recording(duration_s=600.0)
else:
    try:
        if Path(subject_path).is_file():
            recording = load_ppgdalia_subject(subject_path)
        else:
            st.info("Enter the path to an extracted PPG-DaLiA subject pickle.")
    except Exception as exc:
        st.error(f"Could not load this subject file: {exc}")

if recording is None:
    st.stop()

with st.spinner("Processing signals…"):
    result = analyze_recording(
        recording,
        window_seconds=float(window_seconds),
        step_seconds=float(step_seconds),
        quality_threshold=threshold,
    )
segments: pd.DataFrame = result["segments"]
summary = result["summary"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Recording", recording.subject_id)
c2.metric("Duration", f"{recording.duration_s / 60:.1f} min")
c3.metric("PPG peaks", f"{len(result['ppg_peaks']):,}")
c4.metric("Usable windows", f"{summary['usable_windows_percent']:.1f}%")

st.subheader("Heart-rate comparison")
chart_data = segments.melt(
    id_vars=["start_s"],
    value_vars=["ppg_hr_bpm", "ecg_reference_hr_bpm"],
    var_name="signal",
    value_name="heart_rate_bpm",
)
chart_data["time_min"] = chart_data["start_s"] / 60.0
fig = px.line(chart_data, x="time_min", y="heart_rate_bpm", color="signal",
              labels={"time_min": "Time (minutes)", "heart_rate_bpm": "Heart rate (bpm)"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("Segment quality")
quality_fig = px.scatter(
    segments, x="start_s", y="quality_score", color="quality_label",
    hover_data=["motion_rms", "interval_plausibility", "morphology_consistency"],
    labels={"start_s": "Time (s)", "quality_score": "Heuristic quality score"},
)
quality_fig.add_hline(y=threshold, line_dash="dash")
st.plotly_chart(quality_fig, use_container_width=True)

st.subheader("PRV and HRV (exploratory)")
prv = summary["ppg_prv_5min_clean_windows"]
hrv = summary["ecg_hrv_5min_matching_clean_windows"]
left, right = st.columns(2)
with left:
    st.markdown("**PPG-derived PRV**")
    st.json(prv)
with right:
    st.markdown("**ECG-derived HRV**")
    st.json(hrv)
st.caption(
    "These are exploratory aggregates across accepted windows, not continuous conventional five-minute "
    "measurements. PRV and HRV are not interchangeable; PPG pulse detection can add variability."
)

st.subheader("Signal preview")
preview_seconds = st.slider("Preview duration (seconds)", 5, 30, 15)
preview_n = int(preview_seconds * recording.fs_ppg)
preview = pd.DataFrame({
    "time_s": [i / recording.fs_ppg for i in range(preview_n)],
    "raw_ppg": recording.ppg[:preview_n],
    "filtered_ppg": result["ppg_filtered"][:preview_n],
})
st.line_chart(preview.set_index("time_s"))

st.subheader("Heart-rate evaluation")
left, right = st.columns(2)
left.markdown("**All evaluated windows**")
left.json(summary["heart_rate_evaluation_all"])
right.markdown("**Quality-accepted windows**")
right.json(summary["heart_rate_evaluation_usable_only"])
with st.expander("Show segment metrics"):
    st.dataframe(segments, use_container_width=True)
st.download_button("Download segment metrics CSV", data=segments.to_csv(index=False),
                   file_name="pulseguard_segment_metrics.csv", mime="text/csv")
st.download_button("Download summary JSON", data=json.dumps(summary, indent=2),
                   file_name="pulseguard_summary.json", mime="application/json")
