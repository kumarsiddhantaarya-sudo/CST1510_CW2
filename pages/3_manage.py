"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login

st.set_page_config(page_title="Manage", layout="wide")
require_login()  #if the user is not logged in, the page stops here

st.title("Manage the data")
conn = connect_database()  #open the database

#Load the table so we know what columns and data types we have
df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

#Work out which columns hold numbers so each one gets a number box or a text box
columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

#Three tabs, one for each job
add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    #A form waits for the button so nothing is saved while you are still typing
    with st.form("add_form"):
        values = {}  #will hold what the user types, one entry per column
        for column in columns:  #make one input box for every column
            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"):
            add_record(conn, values)  #save the new row in the database
            st.success("Row added.")

with edit_tab:
    #The row_id is the number shown in the first column of the Data page
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    #Show a number box or text box depending on the chosen columns type
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        #update_record returns True if it found the row and False if the id doesn't exist
        if update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it for good")  #safety check before deleting
    if st.button("Delete row", disabled=not sure):  #greyed out until the box is ticked
        #delete_record returns True if a row was removed and False if the id doesn't exist
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()  #close the database connection at the end of every run