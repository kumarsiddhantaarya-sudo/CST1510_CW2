"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

Question: which language has the highest average number of stars (or forks, etc.)?
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()  #stops the page if the user is not logged in

st.title("Dashboard")

#Loads all rows into a table, then close the connection
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

#Work out which columns hold text and which hold numbers
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

#Sidebar chooses what to group by and what to measure
default_group = text_columns.index("language") if "language" in text_columns else 0
category = st.sidebar.selectbox("Group by (text column)", text_columns, index=default_group)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

#Sidebar filter keeps only the values that are ticked
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

#Headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

#Two charts side by side
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

averages = df.groupby(category)[value].mean()
st.success(f"Highest average {value}: {averages.idxmax()} ({round(averages.max(), 2)})")

#Line chart of every rows value
st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))