import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")  # headless rendering for Streamlit

from modules.log_input import load_log_lines
from modules.preprocessor import parse_log_lines
from modules.detector import run_all_detections

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="Log Analysis Tool",
    page_icon="🛡️",
    layout="wide"
)

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.title("🛡️ Log Analysis Tool")
    st.caption("Suspicious Activity Detection System")
    st.divider()

    st.subheader("1. Upload log file")
    uploaded_file = st.file_uploader(
        "Supported formats: .log, .txt",
        type=["log", "txt"],
        label_visibility="collapsed"
    )

    st.subheader("2. Detection settings")
    threshold = st.slider("Failed login threshold", min_value=3, max_value=15, value=5)
    window = st.slider("Time window (minutes)", min_value=1, max_value=30, value=5)

    col1, col2 = st.columns(2)
    with col1:
        work_start = st.number_input("Work start (hr)", min_value=0, max_value=12, value=8)
    with col2:
        work_end = st.number_input("Work end (hr)", min_value=12, max_value=23, value=18)

    st.divider()
    run = st.button("▶ Run Analysis", type="primary", use_container_width=True)

# ── Main area ─────────────────────────────────────────────────
if not uploaded_file:
    st.markdown("## Welcome")
    st.info("Upload a log file in the sidebar and click **Run Analysis** to get started.")

    with st.expander("Expected log format"):
        st.code(
            "2024-01-15 08:32:01 FAILED LOGIN user=admin ip=192.168.1.10\n"
            "2024-01-15 09:00:00 SUCCESS LOGIN user=mary ip=192.168.1.20",
            language="text"
        )
    st.stop()

if not run:
    st.markdown("## Ready")
    st.success(f"File **{uploaded_file.name}** loaded. Click **Run Analysis** in the sidebar.")
    st.stop()

# ── Run analysis ──────────────────────────────────────────────
with st.spinner("Processing log file..."):
    lines = load_log_lines(uploaded_file=uploaded_file)
    df = parse_log_lines(lines)

if df.empty:
    st.error("No valid log entries found. Check that your log matches the expected format.")
    with st.expander("Expected log format"):
        st.code(
            "2024-01-15 08:32:01 FAILED LOGIN user=admin ip=192.168.1.10\n"
            "2024-01-15 09:00:00 SUCCESS LOGIN user=mary ip=192.168.1.20",
            language="text"
        )
    st.stop()

alerts = run_all_detections(
    df,
    threshold=threshold,
    window_minutes=window,
    work_start=int(work_start),
    work_end=int(work_end)
)
alerts_df = pd.DataFrame(alerts) if alerts else pd.DataFrame()

# ── Metrics ───────────────────────────────────────────────────
st.subheader("Summary")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Log entries parsed", len(df))
m2.metric("Alerts raised", len(alerts))
m3.metric("Unique users", df["user"].nunique())
m4.metric("Unique IPs", df["ip"].nunique())

st.divider()

# ── Tabs ──────────────────────────────────────────────────────
tab_overview, tab_alerts, tab_raw, tab_download = st.tabs([
    "📊 Overview", "⚠️ Alerts", "📄 Raw logs", "⬇️ Download report"
])

# ── Tab 1: Overview ───────────────────────────────────────────
with tab_overview:
    if not alerts:
        st.success("✅ No suspicious activity detected in this log file.")
    else:
        col_chart, col_table = st.columns([1, 1])

        with col_chart:
            st.markdown("**Alerts by type**")
            counts = alerts_df["type"].value_counts()
            color_map = {
                "BRUTE FORCE": "#E24B4A",
                "UNKNOWN IP":  "#EF9F27",
                "AFTER HOURS": "#888780"
            }
            bar_colors = [color_map.get(t, "#888780") for t in counts.index]

            fig, ax = plt.subplots(figsize=(5, 3))
            counts.plot(kind="bar", ax=ax, color=bar_colors, edgecolor="none")
            ax.set_xlabel("")
            ax.set_ylabel("Count")
            ax.tick_params(axis="x", rotation=0)
            ax.spines[["top", "right"]].set_visible(False)
            plt.tight_layout()
            st.pyplot(fig)

        with col_table:
            st.markdown("**Event breakdown**")
            event_counts = df["event"].value_counts().reset_index()
            event_counts.columns = ["Event", "Count"]
            st.dataframe(event_counts, use_container_width=True, hide_index=True)

            st.markdown("**Top IPs by failed logins**")
            top_ips = (
                df[df["event"] == "FAILED LOGIN"]
                .groupby("ip")
                .size()
                .reset_index(name="Failed logins")
                .sort_values("Failed logins", ascending=False)
                .head(5)
            )
            st.dataframe(top_ips, use_container_width=True, hide_index=True)

# ── Tab 2: Alerts ─────────────────────────────────────────────
with tab_alerts:
    if not alerts:
        st.success("✅ No suspicious activity detected.")
    else:
        st.markdown(f"**{len(alerts)} suspicious event(s) detected**")

        badge = {
            "BRUTE FORCE": "🔴",
            "UNKNOWN IP":  "🟠",
            "AFTER HOURS": "🟡"
        }

        for i, alert in enumerate(alerts, 1):
            icon = badge.get(alert["type"], "⚪")
            label = f"{icon} [{alert['type']}]  {alert['user']}  ·  {alert['ip']}  ·  {alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}"

            with st.expander(label):
                c1, c2, c3 = st.columns(3)
                c1.markdown(f"**User**\n\n`{alert['user']}`")
                c2.markdown(f"**IP address**\n\n`{alert['ip']}`")
                c3.markdown(f"**Time**\n\n`{alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}`")
                st.info(alert["detail"])

# ── Tab 3: Raw logs ───────────────────────────────────────────
with tab_raw:
    st.markdown("**Parsed log entries**")
    st.dataframe(df, use_container_width=True, hide_index=True)

# ── Tab 4: Download ───────────────────────────────────────────
with tab_download:
    if alerts_df.empty:
        st.info("No alerts to download — log file appears clean.")
    else:
        st.markdown("**Download alerts as CSV**")
        csv = alerts_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download suspicious_activity_report.csv",
            data=csv,
            file_name="suspicious_activity_report.csv",
            mime="text/csv",
            use_container_width=True
        )
        st.dataframe(alerts_df, use_container_width=True, hide_index=True)