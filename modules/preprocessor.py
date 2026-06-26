import re
import pandas as pd

LOG_PATTERN = re.compile(
    r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+(FAILED LOGIN|SUCCESS LOGIN)\s+user=(\S+)\s+ip=(\S+)'
)

def parse_log_lines(lines):
    """
    Parse raw log lines into a clean DataFrame.
    Columns: timestamp, event, user, ip
    """
    records = []

    for line in lines:
        match = LOG_PATTERN.search(line.strip())
        if match:
            timestamp, event, user, ip = match.groups()
            records.append({
                "timestamp": pd.to_datetime(timestamp),
                "event": event,
                "user": user,
                "ip": ip
            })

    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)
    df = df.drop_duplicates()
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df