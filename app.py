import streamlit as st
import pandas as pd
import json
from datetime import date
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Load credentials from Streamlit secrets
creds_dict = json.loads(st.secrets["gcp_service_account"])
SPREADSHEET_ID = st.secrets["SPREADSHEET_ID"]

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
credentials = service_account.Credentials.from_service_account_info(creds_dict, scopes=SCOPES)

service = build("sheets", "v4", credentials=credentials)
sheet = service.spreadsheets()
SHEET_NAME = "Activities"

st.set_page_config(page_title="Ripples in Motion", layout="centered")

st.title("🏃 Daily Activity Tracker")

# --- Form to add new activity ---
with st.form("activity_form"):
    col1, col2 = st.columns(2)
    with col1:
        act_date = st.date_input("Date", value=date.today())
        activity = st.text_input("Activity (e.g., Running, Walking)")
    with col2:
        duration = st.text_input("Duration / Steps", "")
        metric = st.selectbox("Metric", ["minutes", "steps"])
    notes = st.text_area("Notes (optional)", "")

    submitted = st.form_submit_button("➕ Add Activity")
    if submitted:
        row = [str(act_date), activity, duration, metric, notes]
        body = {"values": [row]}
        sheet.values().append(
            spreadsheetId=SPREADSHEET_ID,
            range=f"{SHEET_NAME}!A:E",
            valueInputOption="USER_ENTERED",
            body=body
        ).execute()
        st.success("Activity saved ✅")

# --- Show existing data ---
st.subheader("📊 Activity History")
resp = sheet.values().get(
    spreadsheetId=SPREADSHEET_ID, range=f"{SHEET_NAME}!A:E"
).execute()
values = resp.get("values", [])

if len(values) > 1:
    df = pd.DataFrame(values[1:], columns=values[0])  # assume first row is header
    st.dataframe(df[::-1])  # show newest on top

    # simple chart
    if "Duration" in df.columns:
        df["Duration"] = pd.to_numeric(df["Duration"], errors="coerce")
        st.line_chart(df, x="Date", y="Duration")
else:
    st.info("No activities yet. Add your first one above ⬆️")
