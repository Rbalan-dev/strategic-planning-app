import streamlit as st
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("strategic_planning.db")

# -------------------------------
# Database setup
# -------------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS individual_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            role TEXT,
            section TEXT,
            question TEXT,
            answer TEXT,
            timestamp TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS organization_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department TEXT,
            section TEXT,
            question TEXT,
            answer TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_individual_responses(data):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.executemany("""
        INSERT INTO individual_plans (name, role, section, question, answer, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()
    conn.close()

def save_organization_responses(data):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.executemany("""
        INSERT INTO organization_plans (department, section, question, answer, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, data)
    conn.commit()
    conn.close()

# -------------------------------
# Strategic Planning Questions
# -------------------------------
sections = {
    "Examine Your Past": [
        "What did you do to get you to where you are now?",
        "What did you do right?",
        "What did you do wrong?",
        "What lessons have you learned?",
    ],
    "Create Your Perfect Future": [
        "Where do you want to be in the future (long term)?",
        "Where do you want to be in the next 1 year?",
        "What would success look like to you/your organization?",
    ],
    "Next Steps to Take": [
        "How are you intending to get there?",
        "What is your plan in detail?",
        "What can we do to help you as a company?",
        "What resources or support will you need?",
    ],
}

# -------------------------------
# Streamlit Layout
# -------------------------------
st.set_page_config(page_title="Strategic Planning Tool", layout="wide")
st.title("📈 Strategic Planning Application")
st.markdown("Use this app to plan your **individual** or **organizational** strategy.")

# Initialize DB
init_db()

tab1, tab2, tab3 = st.tabs(["Individual Planning", "Organizational Planning", "View All Responses"])

# -------------------------------
# Individual Planning
# -------------------------------
with tab1:
    st.header("🧍 Individual Strategic Plan")
    name = st.text_input("Your Name")
    role = st.text_input("Your Role / Position")

    if name and role:
        responses = []
        for section, questions in sections.items():
            st.subheader(section)
            for q in questions:
                answer = st.text_area(q, key=f"{name}_{q}")
                if answer:
                    responses.append((name, role, section, q, answer, datetime.now().isoformat()))

        if st.button("Save Individual Plan"):
            if responses:
                save_individual_responses(responses)
                st.success("✅ Your individual strategic plan has been saved.")
            else:
                st.warning("Please answer at least one question before saving.")
    else:
        st.info("Enter your name and role to start filling the plan.")

# -------------------------------
# Organizational Planning
# -------------------------------
with tab2:
    st.header("🏢 Organizational Strategic Plan")
    department = st.text_input("Department / Business Unit")

    if department:
        responses = []
        for section, questions in sections.items():
            st.subheader(section)
            for q in questions:
                answer = st.text_area(q, key=f"{department}_{q}")
                if answer:
                    responses.append((department, section, q, answer, datetime.now().isoformat()))

        if st.button("Save Organizational Plan"):
            if responses:
                save_organization_responses(responses)
                st.success("✅ Organizational strategic plan has been saved.")
            else:
                st.warning("Please answer at least one question before saving.")
    else:
        st.info("Enter a department name to start filling the organizational plan.")

# -------------------------------
# View All Responses
# -------------------------------
with tab3:
    st.header("📋 View All Saved Plans")
    conn = sqlite3.connect(DB_PATH)
    ind_rows = conn.execute("SELECT id, name, role, section, question, answer, timestamp FROM individual_plans ORDER BY id DESC").fetchall()
    org_rows = conn.execute("SELECT id, department, section, question, answer, timestamp FROM organization_plans ORDER BY id DESC").fetchall()
    conn.close()

    st.subheader("Individual Plans")
    if ind_rows:
        st.dataframe(ind_rows, height=300)
    else:
        st.info("No individual plans saved yet.")

    st.subheader("Organizational Plans")
    if org_rows:
        st.dataframe(org_rows, height=300)
    else:
        st.info("No organizational plans saved yet.")
