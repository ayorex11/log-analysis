# 🛡️ Log Analysis Tool — Suspicious Activity Detection

A lightweight, Python-based log analysis system that automatically scans log files and flags suspicious activity such as brute-force login attempts, logins from unknown IP addresses, and access outside working hours. Built with Streamlit for a clean, browser-based interface — no installation of a desktop app required.

---

## Table of contents

- [Features](#features)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Running the app](#running-the-app)
- [How to use the app](#how-to-use-the-app)
- [Log file format](#log-file-format)
- [Detection parameters](#detection-parameters)
- [Understanding the results](#understanding-the-results)
- [Deploying to the web (free)](#deploying-to-the-web-free)
- [Limitations](#limitations)

---

## Features

- Upload any `.log` or `.txt` log file directly in the browser
- Automatically parses and cleans raw log data
- Detects three categories of suspicious activity:
  - Brute-force login attempts
  - Logins from unknown/untrusted IP addresses
  - Logins outside normal working hours
- Displays a summary dashboard with metrics and charts
- Lists all alerts with full details in an expandable view
- Lets you download a full CSV report of all detected threats
- All detection thresholds are adjustable — no code changes needed

---

## Project structure

```
log_analysis_tool/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── modules/
│   ├── __init__.py         # Empty — marks modules as a package
│   ├── log_input.py        # Reads log files (upload or local path)
│   ├── preprocessor.py     # Parses and cleans raw log lines into a DataFrame
│   └── detector.py         # Rule-based detection logic
└── sample_logs/
    └── auth.log            # Sample log file for testing
```

---

## Requirements

- Python 3.8 or higher
- pip (comes with Python)
- An internet connection (only needed for the first install)

To check your Python version:

```bash
python --version
```

---

## Installation

### Step 1 — Clone or download the project

If you have Git installed:

```bash
git clone https://github.com/your-username/log_analysis_tool.git
cd log_analysis_tool
```

Or download the ZIP from GitHub and extract it, then open a terminal inside the folder.

### Step 2 — Create a virtual environment (recommended)

A virtual environment keeps the project's dependencies separate from your system Python.

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

You should see `(venv)` appear at the start of your terminal prompt.

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

This installs:

| Package | Version | Purpose |
|---|---|---|
| `streamlit` | latest | Web-based user interface |
| `pandas` | latest | Log data parsing and analysis |
| `matplotlib` | latest | Alert charts and visualizations |

---

## Running the app

Make sure your virtual environment is active, then run:

```bash
streamlit run app.py
```

Streamlit will automatically open the app in your default browser at:

```
http://localhost:8501
```

If it does not open automatically, copy that URL and paste it into your browser manually.

To stop the app, press `Ctrl + C` in the terminal.

---

## How to use the app

### 1. Upload a log file

In the left sidebar, click the file uploader and select a `.log` or `.txt` file from your computer. The app accepts any log file that matches the [expected format](#log-file-format) described below.

You can test with the included sample file at `sample_logs/auth.log`.

### 2. Adjust detection settings

Still in the sidebar, configure the detection parameters to match your environment. See [Detection parameters](#detection-parameters) for a full explanation of each one.

### 3. Run the analysis

Click the **▶ Run Analysis** button. The app will parse the log file, apply all detection rules, and display the results.

### 4. Review the results

Results are split across four tabs:

| Tab | What it shows |
|---|---|
| **📊 Overview** | Summary metrics, a bar chart of alert types, top IPs by failed logins |
| **⚠️ Alerts** | Every flagged event with full details — user, IP, time, and reason |
| **📄 Raw logs** | The full parsed log table so you can inspect the underlying data |
| **⬇️ Download report** | Download all alerts as a CSV file |

---

## Log file format

The app expects log entries in the following format, one entry per line:

```
YYYY-MM-DD HH:MM:SS EVENT_TYPE user=USERNAME ip=IP_ADDRESS
```

**Supported event types:**

| Event type | Description |
|---|---|
| `FAILED LOGIN` | A login attempt that was rejected |
| `SUCCESS LOGIN` | A login attempt that succeeded |

**Example entries:**

```
2024-01-15 08:32:01 FAILED LOGIN user=admin ip=192.168.1.10
2024-01-15 08:32:05 FAILED LOGIN user=admin ip=192.168.1.10
2024-01-15 09:00:00 SUCCESS LOGIN user=mary ip=192.168.1.20
2024-01-15 02:45:00 SUCCESS LOGIN user=john ip=45.33.22.11
```

Lines that do not match this format are silently skipped during parsing. The app will show an error if no valid lines are found at all.

> **Note:** The sample file at `sample_logs/auth.log` is already in the correct format and can be used immediately for testing.

---

## Detection parameters

All parameters are adjustable in the sidebar — no code editing required.

### Failed login threshold

**Sidebar label:** `Failed login threshold`
**Default:** `5`
**Range:** `3 – 15`

The minimum number of failed login attempts from a single IP address within the time window before a **BRUTE FORCE** alert is raised.

- Set it **lower** (e.g. 3) if you want to catch attackers who move slowly to avoid detection.
- Set it **higher** (e.g. 10) in environments where users regularly mistype passwords, to reduce false positives.

---

### Time window

**Sidebar label:** `Time window (minutes)`
**Default:** `5`
**Range:** `1 – 30`

The rolling time window (in minutes) used to count failed login attempts per IP. The system checks whether the threshold is exceeded within any consecutive window of this length.

- A **shorter window** (e.g. 2 minutes) catches rapid automated attacks.
- A **longer window** (e.g. 15 minutes) catches slower, more spread-out attacks.

---

### Work hours start

**Sidebar label:** `Work start (hr)`
**Default:** `8` (8:00 AM)
**Range:** `0 – 12`

The start of your organization's normal working hours, in 24-hour format. Successful logins before this hour will trigger an **AFTER HOURS** alert.

---

### Work hours end

**Sidebar label:** `Work end (hr)`
**Default:** `18` (6:00 PM)
**Range:** `12 – 23`

The end of your organization's normal working hours, in 24-hour format. Successful logins at or after this hour will trigger an **AFTER HOURS** alert.

---

### Trusted IP prefix

**Location:** `modules/detector.py`, line 5
**Default:** `"192.168."`

This is the only parameter that requires a code change. It defines which IP address range is considered trusted/internal. Any successful login from an IP that does **not** start with this prefix will trigger an **UNKNOWN IP** alert.

To change it, open `modules/detector.py` and edit this line:

```python
KNOWN_IP_PREFIX = "192.168."  # change this to match your network
```

**Examples:**

| Network | Value to set |
|---|---|
| Home/office LAN (default) | `"192.168."` |
| Corporate network `10.x.x.x` | `"10."` |
| Specific subnet `172.16.x.x` | `"172.16."` |

---

## Understanding the results

### Alert types

| Alert | Icon | Meaning |
|---|---|---|
| BRUTE FORCE | 🔴 | An IP made repeated failed login attempts in a short window — likely an automated attack |
| UNKNOWN IP | 🟠 | A successful login came from an IP outside your trusted network range |
| AFTER HOURS | 🟡 | A successful login happened outside your defined working hours |

### Summary metrics

| Metric | What it means |
|---|---|
| Log entries parsed | Total number of valid lines read from the file |
| Alerts raised | Total number of suspicious events detected across all rules |
| Unique users | Number of distinct usernames seen in the log |
| Unique IPs | Number of distinct IP addresses seen in the log |

### CSV report

The downloaded CSV contains one row per alert with these columns:

| Column | Description |
|---|---|
| `type` | Alert category (BRUTE FORCE, UNKNOWN IP, AFTER HOURS) |
| `user` | Username involved |
| `ip` | IP address involved |
| `timestamp` | Date and time of the event |
| `detail` | Human-readable description of why the alert was raised |

---

## Deploying to the web (free)

You can host this app online for free using **Streamlit Community Cloud** so anyone with the link can use it without installing Python.

### Step 1 — Push your project to GitHub

Create a new repository on [github.com](https://github.com) and push your project:

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/log_analysis_tool.git
git push -u origin main
```

### Step 2 — Deploy on Streamlit Community Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account
2. Click **New app**
3. Select your repository and branch
4. Set the **Main file path** to `app.py`
5. Click **Deploy**

Your app will be live at a public URL within 2–3 minutes. Streamlit reads your `requirements.txt` automatically and installs everything it needs.

### Step 3 — Share the link

Copy the URL from your browser and share it. Anyone can open it and upload a log file — no Python or installation required on their end.

---

## Limitations

- Detection is **rule-based only** — it will not catch novel or sophisticated attacks that don't match the defined patterns.
- The trusted IP check uses a **prefix match**, not a full subnet mask — for production use, consider replacing it with proper CIDR range checking.
- The app is designed for **small to medium log files**. Very large files (hundreds of thousands of lines) may be slow to parse in the browser.
- **False positives** are possible — for example, a user working late will trigger an AFTER HOURS alert even if their access is legitimate.
- The log format parser expects a specific structure. Logs from real systems (e.g. Linux `/var/log/auth.log`, Windows Event Viewer exports) will need to be pre-processed or the parser in `modules/preprocessor.py` will need to be adapted.

---

## Author

**Oloko Olasunkanmi Victor** — 22/9936
Department of Cyber Security, Caleb University
Supervised by Prof. K. Moses Aregbesola
"# log-analysis" 
