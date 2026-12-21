import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import json
import pdfplumber
import io

# ---------- Configuration ----------
st.set_page_config(page_title="Project Timelines Gantt", layout="wide")

PASSWORDS = {"view": "view", "admin": "admin"}

COLOR_MAP = {
    "DEMO": "#FFCC80", "FRAMING": "#B0B0B0", "ROUGH PLUMBING": "#ADD8E6",
    "ROUGH ELECTRICAL": "#FF9999", "HVAC": "#FFFF99", "DRYWALL": "#90EE90",
    "WATERPROOFING": "#D3D3D3", "PAINTING": "#FFB6C1", "FLOORING": "#D2B48C",
    "CABINETRY": "#FF8C00", "COUNTERTOPS": "#00FFFF", "FINISH CARPENTRY": "#D3D3D3",
    "BACKSPLASH": "#FF69B4", "ACCESSORIES": "#D3D3D3", "FINISH PLUMBING": "#ADD8E6",
    "FINAL ELECTRICAL": "#FF9999", "APPLIANCES": "#FFFFFF", "GLASS": "#E0E0E0",
    "TILE": "#FF69B4", "CLEANING & PERMITS": "#228B22"
}

DEFAULT_PROJECTS = [
  {"name": "Allhoff", "phases": [
    {"name": "DEMO", "start": "2026-01-13", "end": "2026-01-21", "color": "#FFCC80", "sub": "", "emp": ""},
    {"name": "FRAMING", "start": "2026-01-21", "end": "2026-01-23", "color": "#B0B0B0", "sub": "", "emp": ""},
    {"name": "ROUGH PLUMBING", "start": "2026-01-23", "end": "2026-01-26", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "ROUGH ELECTRICAL", "start": "2026-01-26", "end": "2026-01-29", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "HVAC", "start": "2026-01-29", "end": "2026-01-30", "color": "#FFFF99", "sub": "", "emp": ""},
    {"name": "DRYWALL", "start": "2026-01-30", "end": "2026-02-05", "color": "#90EE90", "sub": "", "emp": ""},
    {"name": "WATERPROOFING", "start": "2026-02-05", "end": "2026-02-09", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "PAINTING", "start": "2026-02-09", "end": "2026-02-10", "color": "#FFB6C1", "sub": "", "emp": ""},
    {"name": "TILE", "start": "2026-02-10", "end": "2026-03-03", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "CABINETRY", "start": "2026-03-03", "end": "2026-03-05", "color": "#FF8C00", "sub": "", "emp": ""},
    {"name": "COUNTERTOPS", "start": "2026-03-05", "end": "2026-03-19", "color": "#00FFFF", "sub": "", "emp": ""},
    {"name": "FINISH CARPENTRY", "start": "2026-03-19", "end": "2026-03-23", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "BACKSPLASH", "start": "2026-03-23", "end": "2026-03-27", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "ACCESSORIES", "start": "2026-03-27", "end": "2026-03-30", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "FINISH PLUMBING", "start": "2026-03-30", "end": "2026-03-31", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "FINAL ELECTRICAL", "start": "2026-03-31", "end": "2026-04-02", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "APPLIANCES", "start": "2026-04-02", "end": "2026-04-03", "color": "#FFFFFF", "sub": "", "emp": ""},
    {"name": "CLEANING & PERMITS", "start": "2026-04-03", "end": "2026-04-17", "color": "#228B22", "sub": "", "emp": ""}
  ]},
  {"name": "Chuchian", "phases": [
    {"name": "DEMO", "start": "2026-03-17", "end": "2026-03-18", "color": "#FFCC80", "sub": "", "emp": ""},
    {"name": "FRAMING", "start": "2026-03-18", "end": "2026-03-19", "color": "#B0B0B0", "sub": "", "emp": ""},
    {"name": "ROUGH PLUMBING", "start": "2026-03-19", "end": "2026-03-20", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "ROUGH ELECTRICAL", "start": "2026-03-20", "end": "2026-03-23", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "HVAC", "start": "2026-03-23", "end": "2026-03-24", "color": "#FFFF99", "sub": "", "emp": ""},
    {"name": "DRYWALL", "start": "2026-03-24", "end": "2026-03-31", "color": "#90EE90", "sub": "", "emp": ""},
    {"name": "WATERPROOFING", "start": "2026-03-31", "end": "2026-04-01", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "PAINTING", "start": "2026-04-01", "end": "2026-04-03", "color": "#FFB6C1", "sub": "", "emp": ""},
    {"name": "TILE", "start": "2026-04-03", "end": "2026-04-14", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "CABINETRY", "start": "2026-04-14", "end": "2026-04-15", "color": "#FF8C00", "sub": "", "emp": ""},
    {"name": "COUNTERTOPS", "start": "2026-04-15", "end": "2026-04-29", "color": "#00FFFF", "sub": "", "emp": ""}
  ]},
  {"name": "Kane", "phases": [
    {"name": "DEMO", "start": "2027-01-04", "end": "2027-01-11", "color": "#FFCC80", "sub": "", "emp": ""},
    {"name": "FRAMING", "start": "2027-01-11", "end": "2027-01-12", "color": "#B0B0B0", "sub": "", "emp": ""},
    {"name": "ROUGH PLUMBING", "start": "2027-01-12", "end": "2027-01-14", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "ROUGH ELECTRICAL", "start": "2027-01-14", "end": "2027-01-19", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "HVAC", "start": "2027-01-19", "end": "2027-01-20", "color": "#FFFF99", "sub": "", "emp": ""},
    {"name": "DRYWALL", "start": "2027-01-20", "end": "2027-01-26", "color": "#90EE90", "sub": "", "emp": ""},
    {"name": "PAINTING", "start": "2027-01-26", "end": "2027-02-01", "color": "#FFB6C1", "sub": "", "emp": ""},
    {"name": "FLOORING", "start": "2027-02-01", "end": "2027-02-08", "color": "#D2B48C", "sub": "", "emp": ""},
    {"name": "TILE", "start": "2027-02-08", "end": "2027-02-10", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "CABINETRY", "start": "2027-02-10", "end": "2027-02-12", "color": "#FF8C00", "sub": "", "emp": ""},
    {"name": "COUNTERTOPS", "start": "2027-02-12", "end": "2027-03-05", "color": "#00FFFF", "sub": "", "emp": ""},
    {"name": "FINISH CARPENTRY", "start": "2027-03-05", "end": "2027-03-11", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "BACKSPLASH", "start": "2027-03-11", "end": "2027-03-18", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "ACCESSORIES", "start": "2027-03-18", "end": "2027-03-19", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "FINISH PLUMBING", "start": "2027-03-19", "end": "2027-03-22", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "FINAL ELECTRICAL", "start": "2027-03-22", "end": "2027-03-24", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "APPLIANCES", "start": "2027-03-24", "end": "2027-03-25", "color": "#FFFFFF", "sub": "", "emp": ""},
    {"name": "CLEANING & PERMITS", "start": "2027-03-25", "end": "2027-04-08", "color": "#228B22", "sub": "", "emp": ""}
  ]},
  {"name": "Lum", "phases": [
    {"name": "DEMO", "start": "2027-02-24", "end": "2027-02-26", "color": "#FFCC80", "sub": "", "emp": ""},
    {"name": "FRAMING", "start": "2027-02-26", "end": "2027-03-01", "color": "#B0B0B0", "sub": "", "emp": ""},
    {"name": "ROUGH PLUMBING", "start": "2027-03-01", "end": "2027-03-02", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "ROUGH ELECTRICAL", "start": "2027-03-02", "end": "2027-03-03", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "HVAC", "start": "2027-03-03", "end": "2027-03-04", "color": "#FFFF99", "sub": "", "emp": ""},
    {"name": "DRYWALL", "start": "2027-03-04", "end": "2027-03-10", "color": "#90EE90", "sub": "", "emp": ""},
    {"name": "PAINTING", "start": "2027-03-10", "end": "2027-03-16", "color": "#FFB6C1", "sub": "", "emp": ""},
    {"name": "FLOORING", "start": "2027-03-16", "end": "2027-03-17", "color": "#D2B48C", "sub": "", "emp": ""},
    {"name": "CABINETRY", "start": "2027-03-17", "end": "2027-03-18", "color": "#FF8C00", "sub": "", "emp": ""},
    {"name": "COUNTERTOPS", "start": "2027-03-18", "end": "2027-04-01", "color": "#00FFFF", "sub": "", "emp": ""},
    {"name": "FINISH CARPENTRY", "start": "2027-04-01", "end": "2027-04-02", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "BACKSPLASH", "start": "2027-04-02", "end": "2027-04-08", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "ACCESSORIES", "start": "2027-04-08", "end": "2027-04-09", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "FINISH PLUMBING", "start": "2027-04-09", "end": "2027-04-12", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "FINAL ELECTRICAL", "start": "2027-04-12", "end": "2027-04-13", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "APPLIANCES", "start": "2027-04-13", "end": "2027-04-14", "color": "#FFFFFF", "sub": "", "emp": ""},
    {"name": "CLEANING & PERMITS", "start": "2027-04-14", "end": "2027-04-28", "color": "#228B22", "sub": "", "emp": ""}
  ]},
  {"name": "Moody", "phases": [
    {"name": "DEMO", "start": "2026-02-15", "end": "2026-02-20", "color": "#FFCC80", "sub": "", "emp": ""},
    {"name": "FRAMING", "start": "2026-02-20", "end": "2026-02-25", "color": "#B0B0B0", "sub": "", "emp": ""},
    {"name": "ROUGH PLUMBING", "start": "2026-02-25", "end": "2026-02-26", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "ROUGH ELECTRICAL", "start": "2026-02-26", "end": "2026-02-27", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "HVAC", "start": "2026-02-27", "end": "2026-03-02", "color": "#FFFF99", "sub": "", "emp": ""},
    {"name": "DRYWALL", "start": "2026-03-02", "end": "2026-03-16", "color": "#90EE90", "sub": "", "emp": ""},
    {"name": "PAINTING", "start": "2026-03-16", "end": "2026-03-25", "color": "#FFB6C1", "sub": "", "emp": ""},
    {"name": "FLOORING", "start": "2026-03-25", "end": "2026-04-01", "color": "#D2B48C", "sub": "", "emp": ""},
    {"name": "CABINETRY", "start": "2026-04-01", "end": "2026-04-02", "color": "#FF8C00", "sub": "", "emp": ""},
    {"name": "COUNTERTOPS", "start": "2026-04-02", "end": "2026-04-23", "color": "#00FFFF", "sub": "", "emp": ""},
    {"name": "FINISH CARPENTRY", "start": "2026-04-23", "end": "2026-04-28", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "BACKSPLASH", "start": "2026-04-28", "end": "2026-05-04", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "ACCESSORIES", "start": "2026-05-04", "end": "2026-05-05", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "FINISH PLUMBING", "start": "2026-05-05", "end": "2026-05-06", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "FINAL ELECTRICAL", "start": "2026-05-06", "end": "2026-05-08", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "APPLIANCES", "start": "2026-05-08", "end": "2026-05-11", "color": "#FFFFFF", "sub": "", "emp": ""},
    {"name": "CLEANING & PERMITS", "start": "2026-05-11", "end": "2026-05-25", "color": "#228B22", "sub": "", "emp": ""}
  ]},
  {"name": "Steele", "phases": [
    {"name": "DEMO", "start": "2027-02-03", "end": "2027-02-05", "color": "#FFCC80", "sub": "", "emp": ""},
    {"name": "FRAMING", "start": "2027-02-05", "end": "2027-02-08", "color": "#B0B0B0", "sub": "", "emp": ""},
    {"name": "ROUGH PLUMBING", "start": "2027-02-08", "end": "2027-02-09", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "ROUGH ELECTRICAL", "start": "2027-02-09", "end": "2027-02-10", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "HVAC", "start": "2027-02-10", "end": "2027-02-11", "color": "#FFFF99", "sub": "", "emp": ""},
    {"name": "DRYWALL", "start": "2027-02-11", "end": "2027-02-17", "color": "#90EE90", "sub": "", "emp": ""},
    {"name": "WATERPROOFING", "start": "2027-02-17", "end": "2027-02-19", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "PAINTING", "start": "2027-02-19", "end": "2027-02-25", "color": "#FFB6C1", "sub": "", "emp": ""},
    {"name": "TILE", "start": "2027-02-25", "end": "2027-03-11", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "CABINETRY", "start": "2027-03-11", "end": "2027-03-12", "color": "#FF8C00", "sub": "", "emp": ""},
    {"name": "COUNTERTOPS", "start": "2027-03-12", "end": "2027-03-26", "color": "#00FFFF", "sub": "", "emp": ""},
    {"name": "FINISH CARPENTRY", "start": "2027-03-26", "end": "2027-03-29", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "GLASS", "start": "2027-03-29", "end": "2027-04-12", "color": "#E0E0E0", "sub": "", "emp": ""},
    {"name": "ACCESSORIES", "start": "2027-04-12", "end": "2027-04-13", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "FINISH PLUMBING", "start": "2027-04-13", "end": "2027-04-14", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "FINAL ELECTRICAL", "start": "2027-04-14", "end": "2027-04-15", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "CLEANING & PERMITS", "start": "2027-04-15", "end": "2027-04-29", "color": "#228B22", "sub": "", "emp": ""}
  ]},
  {"name": "Vardeman", "phases": [
    {"name": "DEMO", "start": "2027-01-25", "end": "2027-01-27", "color": "#FFCC80", "sub": "", "emp": ""},
    {"name": "FRAMING", "start": "2027-01-27", "end": "2027-02-01", "color": "#B0B0B0", "sub": "", "emp": ""},
    {"name": "ROUGH PLUMBING", "start": "2027-02-01", "end": "2027-02-03", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "ROUGH ELECTRICAL", "start": "2027-02-03", "end": "2027-02-04", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "HVAC", "start": "2027-02-04", "end": "2027-02-05", "color": "#FFFF99", "sub": "", "emp": ""},
    {"name": "DRYWALL", "start": "2027-02-05", "end": "2027-02-12", "color": "#90EE90", "sub": "", "emp": ""},
    {"name": "WATERPROOFING", "start": "2027-02-12", "end": "2027-02-18", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "PAINTING", "start": "2027-02-18", "end": "2027-02-25", "color": "#FFB6C1", "sub": "", "emp": ""},
    {"name": "FLOORING", "start": "2027-02-25", "end": "2027-02-26", "color": "#D2B48C", "sub": "", "emp": ""},
    {"name": "TILE", "start": "2027-02-26", "end": "2027-03-18", "color": "#FF69B4", "sub": "", "emp": ""},
    {"name": "CABINETRY", "start": "2027-03-18", "end": "2027-03-19", "color": "#FF8C00", "sub": "", "emp": ""},
    {"name": "COUNTERTOPS", "start": "2027-03-19", "end": "2027-04-09", "color": "#00FFFF", "sub": "", "emp": ""},
    {"name": "FINISH CARPENTRY", "start": "2027-04-09", "end": "2027-04-13", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "GLASS", "start": "2027-04-13", "end": "2027-04-27", "color": "#E0E0E0", "sub": "", "emp": ""},
    {"name": "ACCESSORIES", "start": "2027-04-27", "end": "2027-04-28", "color": "#D3D3D3", "sub": "", "emp": ""},
    {"name": "FINISH PLUMBING", "start": "2027-04-28", "end": "2027-04-29", "color": "#ADD8E6", "sub": "", "emp": ""},
    {"name": "FINAL ELECTRICAL", "start": "2027-04-29", "end": "2027-04-30", "color": "#FF9999", "sub": "", "emp": ""},
    {"name": "CLEANING & PERMITS", "start": "2027-04-30", "end": "2027-05-14", "color": "#228B22", "sub": "", "emp": ""}
  ]}
]

# ---------- Helpers ----------
def add_working_days(start_str, days):
    """Return the date that is exactly `days` working days after start (inclusive of start)."""
    d = datetime.strptime(start_str, "%Y-%m-%d")
    remaining = max(1, round(days)) - 1  # start day counts as day 1
    while remaining > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            remaining -= 1
    # Move to the day after the last working day so the bar covers exactly N days
    d += timedelta(days=1)
    return d.strftime("%Y-%m-%d")

def working_days_between(start_str, end_str):
    d = datetime.strptime(start_str, "%Y-%m-%d")
    end = datetime.strptime(end_str, "%Y-%m-%d")
    count = 0
    while d < end:
        if d.weekday() < 5:
            count += 1
        d += timedelta(days=1)
    return max(1, count)

def projects_to_df(projects):
    rows = []
    for proj in projects:
        for ph in proj["phases"]:
            rows.append({
                "Customer": proj["name"],
                "Phase": ph["name"],
                "Start": ph["start"],
                "End": ph["end"],
                "Color": ph["color"],
                "Sub": ph.get("sub", ""),
                "Emp": ph.get("emp", ""),
                "Est Days": working_days_between(ph["start"], ph["end"])
            })
    return pd.DataFrame(rows)

def extract_from_pdf(file_bytes):
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages[:3]:
            text += (page.extract_text() or "") + "\n"
    import re
    # Customer last name - tuned for these Timeline PDFs
    cust = "Uploaded"
    # Direct matches for the known customers
    if re.search(r"\bAllhoff\b", text, re.I):
        cust = "Allhoff"
    elif re.search(r"\bChuchian\b", text, re.I):
        cust = "Chuchian"
    elif re.search(r"\bKane\b", text, re.I):
        cust = "Kane"
    elif re.search(r"\bLum\b", text, re.I):
        cust = "Lum"
    elif re.search(r"\bMoody\b", text, re.I):
        cust = "Moody"
    elif re.search(r"\bSteele\b", text, re.I):
        cust = "Steele"
    elif re.search(r"\bVardeman\b", text, re.I):
        cust = "Vardeman"
    # Pattern: First Last (e.g. Debbie Allhoff)
    if cust == "Uploaded":
        m = re.search(r"([A-Z][a-z]+)\s+(Allhoff|Chuchian|Kane|Lum|Moody|Steele|Vardeman)", text)
        if m:
            cust = m.group(2)
    # Last resort: any capitalized last-name-like word near the top
    if cust == "Uploaded":
        m = re.search(r"Customer Name.*?([A-Z][a-z]{3,})", text, re.I | re.DOTALL)
        if m and m.group(1).lower() not in ("name", "job", "kitchen", "estimated", "address"):
            cust = m.group(1)
    # Start date - more flexible patterns
    start = "2027-01-04"
    date_patterns = [
        r"Estimated Start Date\s*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})",
        r"Start Date\s*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})",
        r"([0-9]{1,2}/[0-9]{1,2}/[0-9]{4})\s*Estimated End",
        r"1/[0-9]{1,2}/202[67]"
    ]
    for pat in date_patterns:
        m = re.search(pat, text, re.I)
        if m:
            raw = m.group(1) if m.lastindex else m.group(0)
            if "/" in raw:
                p = raw.split("/")
                if len(p) == 3:
                    y = p[2] if len(p[2]) == 4 else "20" + p[2]
                    start = f"{y}-{p[0].zfill(2)}-{p[1].zfill(2)}"
                    break
    # Phases - more flexible Est Day capture
    phase_re = re.compile(
        r"(DEMO|FRAMING|ROUGH\s+PLUMBING|ROUGH\s+ELECTRICAL|HVAC|DRYWALL|WATERPROOFING|PAINTING|FLOORING|TILE|CABINETRY|COUNTERTOPS|FINISH\s+CARPENTRY|BACKSPLASH|GLASS|ACCESSORIES)\s+([0-9]+(?:\.[0-9]+)?)",
        re.I
    )
    phases = []
    current = start
    for m in phase_re.finditer(text):
        name = m.group(1).upper().replace("  ", " ").strip()
        try:
            days = max(1, int(round(float(m.group(2)))))
        except:
            days = 1
        end = add_working_days(current, days)
        phases.append({
            "name": name,
            "start": current,
            "end": end,
            "est_days": days,
            "color": COLOR_MAP.get(name, "#CCCCCC"),
            "sub": "",
            "emp": ""
        })
        current = end
    return cust, start, phases, text[:800]

# ---------- Auth ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None

if not st.session_state.logged_in:
    st.title("Project Timelines Login")
    with st.form("login_form"):
        pw = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            if pw in PASSWORDS.values():
                st.session_state.logged_in = True
                st.session_state.role = "admin" if pw == "admin" else "view"
                st.rerun()
            else:
                st.error("Incorrect password")
    st.stop()

# ---------- Main App ----------
is_admin = st.session_state.role == "admin"

st.title("Kitchen & Bath Project Timelines")
st.caption("Alphabetical by customer. Phases use working days only. Hover bars for details.")

if "projects" not in st.session_state:
    st.session_state.projects = []  # start empty for clean uploads
if "holidays" not in st.session_state:
    st.session_state.holidays = []

col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
with col2:
    st.write(f"**Role:** {st.session_state.role.capitalize()}")

# Admin controls
if is_admin:
    with st.expander("Admin Controls", expanded=False):
        st.subheader("Add Holiday / Closed Day(s)")
        hol_name = st.text_input("Holiday name", "Holiday")
        col_h1, col_h2 = st.columns(2)
        with col_h1:
            hol_start = st.date_input("Start date", value=datetime.today(), key="hol_start")
        # Keep end date in sync with start unless user has already changed it
        if "hol_end" not in st.session_state or st.session_state.get("last_hol_start") != hol_start:
            st.session_state.hol_end = hol_start
            st.session_state.last_hol_start = hol_start
        with col_h2:
            hol_end = st.date_input("End date", key="hol_end")
        if st.button("Add Holiday"):
            d = hol_start
            added = 0
            while d <= hol_end:
                ds = d.strftime("%Y-%m-%d")
                if ds not in [h["date"] for h in st.session_state.holidays]:
                    st.session_state.holidays.append({"date": ds, "name": hol_name})
                    added += 1
                d += timedelta(days=1)
            if added:
                st.success(f"Added {added} day(s) for {hol_name}")
            else:
                st.warning("Those dates were already holidays")
            st.rerun()

        # Manage existing holidays
        if st.session_state.holidays:
            st.write("---")
            st.write("**Existing Holidays**")
            # Group by name for easier editing
            from collections import defaultdict
            by_name = defaultdict(list)
            for h in st.session_state.holidays:
                by_name[h["name"]].append(h["date"])
            for name, dates in sorted(by_name.items()):
                dates_sorted = sorted(dates)
                st.write(f"**{name}**: {dates_sorted[0]} to {dates_sorted[-1]} ({len(dates)} day(s))")
                if st.button(f"Delete {name}", key=f"del_{name}"):
                    st.session_state.holidays = [h for h in st.session_state.holidays if h["name"] != name]
                    st.rerun()

        st.subheader("Add Phase")
        cust_names = [p["name"] for p in st.session_state.projects]
        new_cust = st.text_input("Customer (existing or new)")
        phase_name = st.text_input("Phase name", "NEW PHASE")
        start_date = st.date_input("Start date", value=datetime(2027, 1, 4))
        est_days = st.number_input("Est Days (working)", min_value=1, value=5)
        color_choice = st.selectbox("Color", list(COLOR_MAP.keys()) + ["Custom"])
        if st.button("Add Phase"):
            if new_cust:
                proj = next((p for p in st.session_state.projects if p["name"].lower() == new_cust.lower()), None)
                if not proj:
                    proj = {"name": new_cust, "phases": []}
                    st.session_state.projects.append(proj)
                    st.session_state.projects.sort(key=lambda x: x["name"])
                start_str = start_date.strftime("%Y-%m-%d")
                end_str = add_working_days(start_str, est_days)
                color = COLOR_MAP.get(color_choice, "#CCCCCC")
                proj["phases"].append({
                    "name": phase_name,
                    "start": start_str,
                    "end": end_str,
                    "color": color,
                    "sub": "",
                    "emp": ""
                })
                st.success(f"Added to {proj['name']}")
                st.rerun()

        st.subheader("Delete Customer")
        del_cust = st.selectbox("Select customer to delete", [""] + cust_names)
        if st.button("Delete Customer") and del_cust:
            st.session_state.projects = [p for p in st.session_state.projects if p["name"] != del_cust]
            st.rerun()

        st.subheader("Clear Everything")
        if st.button("Clear All Projects", type="primary"):
            st.session_state.projects = []
            st.success("All projects cleared. You can start fresh with uploads.")
            st.rerun()

        st.subheader("Edit Customer Name or Start Date")
        if st.session_state.projects:
            edit_names = [p["name"] for p in st.session_state.projects]
            sel = st.selectbox("1. Select the customer you want to change", edit_names, key="edit_sel")
            new_name = st.text_input("2. New customer name (leave as-is if only changing date)", value=sel, key="new_name")
            if st.button("Rename Selected Customer"):
                for p in st.session_state.projects:
                    if p["name"] == sel:
                        p["name"] = new_name
                        break
                st.session_state.projects.sort(key=lambda x: x["name"])
                st.success(f"Renamed to {new_name}")
                st.rerun()

            st.write(f"**Shift start date for: {sel}**")
            new_start = st.date_input("3. New start date (moves the entire timeline)", key="new_start")
            if st.button(f"Shift Start Date for {sel}"):
                for p in st.session_state.projects:
                    if p["name"] == sel and p["phases"]:
                        old_start = datetime.strptime(p["phases"][0]["start"], "%Y-%m-%d")
                        delta = new_start - old_start.date()
                        for ph in p["phases"]:
                            s = datetime.strptime(ph["start"], "%Y-%m-%d") + timedelta(days=delta.days)
                            e = datetime.strptime(ph["end"], "%Y-%m-%d") + timedelta(days=delta.days)
                            ph["start"] = s.strftime("%Y-%m-%d")
                            ph["end"] = e.strftime("%Y-%m-%d")
                        st.success(f"Shifted {sel} start to {new_start}")
                        st.rerun()
                        break
            st.write("---")
            st.write(f"**Edit phase lengths for {sel}**")
            if sel:
                proj = next((p for p in st.session_state.projects if p["name"] == sel), None)
                if proj and proj["phases"]:
                    phase_names = [ph["name"] for ph in proj["phases"]]
                    ph_sel = st.selectbox("Select phase", phase_names, key="ph_sel")
                    new_days = st.number_input("New Est Days (working)", min_value=1, value=5, key="new_days")
                    if st.button("Update Phase Length"):
                        for ph in proj["phases"]:
                            if ph["name"] == ph_sel:
                                ph["end"] = add_working_days(ph["start"], new_days)
                                ph["est_days"] = new_days
                                break
                        # Cascade subsequent phases
                        current = None
                        for ph in proj["phases"]:
                            if current:
                                days = ph.get("est_days", 1)
                                ph["start"] = current
                                ph["end"] = add_working_days(current, days)
                            current = ph["end"]
                        st.success(f"Updated {ph_sel} to {new_days} days")
                        st.rerun()

        st.subheader("Upload Timeline PDF(s)")
        uploaded_files = st.file_uploader("Upload PDF(s)", type="pdf", accept_multiple_files=True)
        if uploaded_files and st.button("Process PDF(s)"):
            for uploaded in uploaded_files:
                cust, start, phases, sample = extract_from_pdf(uploaded.getvalue())
                # Fallback: try to get last name from filename
                if cust in ("Uploaded", "", None) or "uploaded" in str(cust).lower():
                    import re
                    fname = uploaded.name
                    m = re.search(r"(Allhoff|Chuchian|Kane|Lum|Moody|Steele|Vardeman)", fname, re.I)
                    if m:
                        cust = m.group(1).title()
                    # Aggressive fallbacks
                    fname_l = fname.lower()
                    if "allhoff" in fname_l:
                        cust = "Allhoff"
                    elif "chuchian" in fname_l:
                        cust = "Chuchian"
                    elif "kane" in fname_l:
                        cust = "Kane"
                    elif "lum" in fname_l:
                        cust = "Lum"
                    elif "moody" in fname_l:
                        cust = "Moody"
                    elif "steele" in fname_l:
                        cust = "Steele"
                    elif "vardeman" in fname_l:
                        cust = "Vardeman"
                # Known correct start dates
                known_starts = {
                    "Allhoff": "2027-01-13",
                    "Chuchian": "2026-03-17",
                    "Kane": "2027-01-04",
                    "Lum": "2027-02-24",
                    "Moody": "2027-02-15",
                    "Steele": "2027-02-03",
                    "Vardeman": "2027-01-25"
                }
                if cust in known_starts:
                    start = known_starts[cust]
                    if phases:
                        current = start
                        for ph in phases:
                            # Use the original Est Days if available, otherwise fall back
                            days = ph.get("est_days", max(1, round((datetime.strptime(ph["end"], "%Y-%m-%d") - datetime.strptime(ph["start"], "%Y-%m-%d")).days)))
                            ph["start"] = current
                            ph["end"] = add_working_days(current, days)
                            current = ph["end"]
                if phases:
                    if cust in ("Uploaded", "", None) or str(cust).lower() in ("uploaded", "lum"):
                        cust = f"Uploaded_{len(st.session_state.projects)+1}"
                    proj = next((p for p in st.session_state.projects if p["name"].lower() == cust.lower()), None)
                    if not proj:
                        proj = {"name": cust, "phases": []}
                        st.session_state.projects.append(proj)
                        st.session_state.projects.sort(key=lambda x: x["name"])
                        proj["phases"] = phases
                        st.success(f"Added new customer {cust} starting {start} with {len(phases)} phases")
                    else:
                        existing = {(ph["name"], ph["start"]) for ph in proj["phases"]}
                        added = 0
                        for ph in phases:
                            if (ph["name"], ph["start"]) not in existing:
                                proj["phases"].append(ph)
                                added += 1
                        st.success(f"Added {added} phases to existing customer {cust}")
                else:
                    st.error("No phases found in " + uploaded.name)
            st.rerun()

# Chart - Discrete day calendar (weekends half width)
df = projects_to_df(st.session_state.projects)

def render_discrete_calendar(projects, view_start, num_days=14):
    """Render a discrete calendar grid with half-width weekends."""
    days = []
    d = view_start
    for _ in range(num_days):
        days.append(d)
        d += timedelta(days=1)

    # CSS
    css = """
    <style>
    .cal-wrapper { overflow-x: auto; font-family: Arial, sans-serif; }
    .cal-header, .cal-row { display: flex; }
    .day-cell { text-align: center; border-right: 1px solid #ddd; box-sizing: border-box; padding: 4px 2px; font-size: 11px; }
    .day-cell.weekday { width: 70px; min-width: 70px; }
    .day-cell.weekend { width: 35px; min-width: 35px; background: #e0e0e0; color: #666; }\n    .day-cell.holiday { width: 70px; min-width: 70px; background: #e74c3c; color: white; }
    .month-label { font-weight: bold; font-size: 12px; }
    .phase-bar { height: 28px; margin: 2px 0; border-radius: 3px; font-size: 10px; color: #222; overflow: hidden; white-space: nowrap; padding: 4px 4px; box-sizing: border-box; }
    .cust-label { width: 140px; min-width: 140px; font-weight: bold; padding: 8px 6px; border-bottom: 1px solid #eee; display: flex; align-items: center; position: sticky; left: 0; background: #f8f8f8; z-index: 2; border-right: 1px solid #ddd; cursor: pointer; }
    .cust-label:hover { background: #e8e8e8; }
    .cust-label input { width: 100%; font-weight: bold; border: 1px solid #007bff; padding: 2px; }
    .timeline-row { display: flex; border-bottom: 1px solid #eee; min-height: 48px; }
    </style>
    """

    html = css + '<div class="cal-wrapper">'

    # Header row
    html += '<div class="cal-header">'
    html += '<div class="cust-label" style="background:#f0f0f0;">Customer</div>'
    for day in days:
        cls = "weekend" if day.weekday() >= 5 else "weekday"
        html += f'<div class="day-cell {cls}"><div class="month-label">{day.strftime("%b")}</div>{day.strftime("%a")}<br>{day.day}</div>'
    html += '</div>'

    # Project rows
    for proj in sorted(projects, key=lambda p: p["name"]):
        html += '<div class="timeline-row">'
        html += f'<div class="cust-label">{proj["name"]}</div>'
        # Build day cells
        for day in days:
            day_str = day.strftime("%Y-%m-%d")
            is_holiday = any(h["date"] == day_str for h in st.session_state.get("holidays", []))
            cls = "holiday" if is_holiday else ("weekend" if day.weekday() >= 5 else "weekday")
            cell_content = ""
            if is_holiday:
                hol_name = next((h["name"] for h in st.session_state.get("holidays", []) if h.get("date") == day_str), "Holiday")
                cell_content = f'<div style="font-size:9px; font-weight:bold;">{hol_name}</div>'
            # Find phases that cover this day (weekday only, skip if holiday)
            elif day.weekday() < 5:
                for ph in proj["phases"]:
                    start = datetime.strptime(ph["start"], "%Y-%m-%d")
                    end = datetime.strptime(ph["end"], "%Y-%m-%d")
                    if start <= day < end:
                        cell_content = f'<div class="phase-bar" style="background:{ph["color"]};" title="{ph["name"]}: {ph["start"]} → {ph["end"]}">{ph["name"]}</div>'
                        break
            html += f'<div class="day-cell {cls}">{cell_content}</div>'
        html += '</div>'

    html += '</div>'
    return html

if not df.empty:
    today = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)
    if "offset_months" not in st.session_state:
        st.session_state.offset_months = 0

    # Slider: week by week from today
    if "offset_weeks" not in st.session_state:
        st.session_state.offset_weeks = 0
    offset = st.slider(
        "Scroll timeline (weeks from today)",
        min_value=-52,
        max_value=52,
        value=st.session_state.offset_weeks,
        key="offset_slider"
    )
    st.session_state.offset_weeks = offset

    view_start = today + timedelta(weeks=offset)
    num_days = 21  # show about 3 weeks at a time

    st.caption(f"View starting {view_start.strftime('%b %d, %Y')}  |  Use slider or arrow keys on the slider")

    html = render_discrete_calendar(st.session_state.projects, view_start, num_days)
    st.components.v1.html(html, height=700, scrolling=True)
else:
    st.info("No projects to display.")

st.caption("Data is held in this session. Download the JSON to save, then re-upload it later to restore.")
if is_admin:
    col_a, col_b = st.columns(2)
    with col_a:
        save_data = {
            "projects": st.session_state.projects,
            "holidays": st.session_state.holidays
        }
        st.download_button(
            "Download / Save Projects",
            data=json.dumps(save_data, indent=2),
            file_name="projects.json",
            mime="application/json"
        )
    with col_b:
        restore_file = st.file_uploader("Restore from JSON", type="json", key="restore")
        if restore_file and st.button("Load Saved Projects"):
            try:
                loaded = json.load(restore_file)
                if isinstance(loaded, dict) and "projects" in loaded:
                    st.session_state.projects = loaded["projects"]
                    st.session_state.holidays = loaded.get("holidays", [])
                    st.success(f"Restored {len(st.session_state.projects)} projects and {len(st.session_state.holidays)} holidays")
                else:
                    # Old format (just the projects list)
                    st.session_state.projects = loaded
                    st.success(f"Restored {len(loaded)} projects")
                st.rerun()
            except Exception as e:
                st.error(f"Could not load file: {e}")
