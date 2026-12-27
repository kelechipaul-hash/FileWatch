
import streamlit as st
import pandas as pd
import re
from pathlib import Path
from datetime import datetime

st.set_page_config(
    page_title="FileWatch Dashboard",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ FileWatch Security Dashboard")
st.write("File Integrity Monitoring and Change History")

LOG_FILE = Path("filewatch.log")


def load_events():
    events = []

    if not LOG_FILE.exists():
        return pd.DataFrame(columns=["Timestamp", "Event", "File"])

    pattern = re.compile(
        r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) - .*? - "
        r"(ADDED|MODIFIED|DELETED): (.+)$"
    )

    with LOG_FILE.open("r", encoding="utf-8", errors="replace") as log:
        for line in log:
            match = pattern.search(line.strip())

            if match:
                events.append({
                    "Timestamp": pd.to_datetime(match.group(1)),
                    "Event": match.group(2),
                    "File": match.group(3)
                })

    return pd.DataFrame(events, columns=["Timestamp", "Event", "File"])


df = load_events()

if df.empty:
    st.info("No file change events found yet.")
else:
    st.subheader("Latest File Changes")

    latest = df.sort_values("Timestamp", ascending=False).head(20)
    st.dataframe(latest, use_container_width=True)

    st.subheader("Change Counts")

    counts = df["Event"].value_counts()

    col1, col2, col3 = st.columns(3)
    col1.metric("Added", int(counts.get("ADDED", 0)))
    col2.metric("Modified", int(counts.get("MODIFIED", 0)))
    col3.metric("Deleted", int(counts.get("DELETED", 0)))

    st.subheader("Change Timeline")

    timeline = (
        df.assign(Hour=df["Timestamp"].dt.floor("h"))
        .groupby(["Hour", "Event"])
        .size()
        .unstack(fill_value=0)
    )

    st.line_chart(timeline)

    st.subheader("Filter Events")

    selected = st.multiselect(
        "Choose change types",
        ["ADDED", "MODIFIED", "DELETED"],
        default=["ADDED", "MODIFIED", "DELETED"]
    )

    filtered = df[df["Event"].isin(selected)]

    st.dataframe(
        filtered.sort_values("Timestamp", ascending=False),
        use_container_width=True
    )

    st.divider()

    st.subheader("📄 Generate Integrity Report")

    report = f"""# FileWatch Integrity Report

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary

- Total events: {len(df)}
- Added files: {int(counts.get('ADDED', 0))}
- Modified files: {int(counts.get('MODIFIED', 0))}
- Deleted files: {int(counts.get('DELETED', 0))}

## Change History

"""

    for _, event in df.sort_values("Timestamp", ascending=False).iterrows():
        report += (
            f"- {event['Timestamp']} | {event['Event']} | "
            f"{event['File']}\n"
        )

    st.download_button(
        label="Download Integrity Report",
        data=report,
        file_name="filewatch_integrity_report.md",
        mime="text/markdown"
    )

st.caption(
    "FileWatch is an educational file integrity monitoring tool. "
    "It does not replace enterprise security monitoring."
)
