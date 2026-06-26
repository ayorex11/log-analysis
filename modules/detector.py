import pandas as pd

KNOWN_IP_PREFIX = "192.168."  # treat this subnet as trusted

def detect_brute_force(df, threshold=5, window_minutes=5):
    """Flag IPs with >= threshold failed logins within the time window."""
    alerts = []
    failed = df[df["event"] == "FAILED LOGIN"].copy()

    for ip, group in failed.groupby("ip"):
        group = group.sort_values("timestamp").reset_index(drop=True)
        for i in range(len(group)):
            window_end = group.loc[i, "timestamp"] + pd.Timedelta(minutes=window_minutes)
            window = group[
                (group["timestamp"] >= group.loc[i, "timestamp"]) &
                (group["timestamp"] <= window_end)
            ]
            if len(window) >= threshold:
                alerts.append({
                    "type": "BRUTE FORCE",
                    "user": group.loc[i, "user"],
                    "ip": ip,
                    "timestamp": group.loc[i, "timestamp"],
                    "detail": f"{len(window)} failed logins within {window_minutes} minutes"
                })
                break  # one alert per IP

    return alerts


def detect_unknown_ip(df):
    """Flag successful logins from IPs outside the known subnet."""
    alerts = []
    logins = df[df["event"] == "SUCCESS LOGIN"]

    for _, row in logins.iterrows():
        if not row["ip"].startswith(KNOWN_IP_PREFIX):
            alerts.append({
                "type": "UNKNOWN IP",
                "user": row["user"],
                "ip": row["ip"],
                "timestamp": row["timestamp"],
                "detail": f"Login from unrecognized IP: {row['ip']}"
            })

    return alerts


def detect_after_hours(df, work_start=8, work_end=18):
    """Flag successful logins outside defined working hours."""
    alerts = []
    logins = df[df["event"] == "SUCCESS LOGIN"]

    for _, row in logins.iterrows():
        hour = row["timestamp"].hour
        if not (work_start <= hour < work_end):
            alerts.append({
                "type": "AFTER HOURS",
                "user": row["user"],
                "ip": row["ip"],
                "timestamp": row["timestamp"],
                "detail": f"Login at {row['timestamp'].strftime('%H:%M')} — outside {work_start}:00–{work_end}:00"
            })

    return alerts


def run_all_detections(df, threshold=5, window_minutes=5, work_start=8, work_end=18):
    """Run every detection rule and return a combined list of alerts."""
    alerts = []
    alerts += detect_brute_force(df, threshold=threshold, window_minutes=window_minutes)
    alerts += detect_unknown_ip(df)
    alerts += detect_after_hours(df, work_start=work_start, work_end=work_end)
    return alerts