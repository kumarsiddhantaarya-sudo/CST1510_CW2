"""
pages/1_Data.py - Week 11: look at the data, search it, filter it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()  #if the user is not logged in, the page stops here

st.title("Data")
conn = connect_database()  #open the database

#Load every row from the database into a table
try:
    df = get_all_records(conn)
except Exception:  #the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

#Search which picks a column and type some text to look for
st.sidebar.header("Search")
search_column = st.sidebar.selectbox("Search in column", get_columns(conn))
search_text = st.sidebar.text_input("Contains")
if search_text:
    #Replace the table with only the rows whose chosen column contains the text
    df = search_records(conn, search_column, search_text)

#Filter which picks a number column and hide rows below a minimum value
st.sidebar.header("Filter")
number_columns = ["stars", "forks", "open_issues", "size"]
filter_column = st.sidebar.selectbox("Filter by", number_columns)
if not df.empty:  #skip if the search matched no rows
    #The slider goes from 0 up to the highest value in the chosen column
    max_value = int(df[filter_column].max())
    if max_value > 0:  #a slider needs a range
        minimum = st.sidebar.slider(f"Minimum {filter_column}", 0, max_value, 0)
        #Keep only the rows at or above the slider value
        df = df[df[filter_column] >= minimum]

#Sort which picks a column and a direction
st.sidebar.header("Sort")
sort_column = st.sidebar.selectbox("Sort by", df.columns)
largest_first = st.sidebar.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)  # ascending is the opposite of "largest first"

#Total number of rows in the database to compare with how many are shown
total = count_records(conn)

# Three headline numbers across the top
c1, c2, c3 = st.columns(3)
c1.metric("Rows shown", f"{len(df)} of {total}")
if not df.empty:
    c2.metric("Average stars", round(df["stars"].mean(), 1))
    c3.metric("Most stars", int(df["stars"].max()))

#Show the table or a warning if the search and filters removed every row
if df.empty:
    st.warning("No rows match your search and filters.")
else:
    st.dataframe(df, hide_index=True)

conn.close()  #close the database connection at the end of every run