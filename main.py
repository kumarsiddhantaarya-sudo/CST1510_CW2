"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

from pathlib import Path

#Streamlit builds the web page
import streamlit as st

#Functions from Week 10 package (app_model). The page never writes SQL itself, it only calls these functions.
from app_model.db import connect_database          #opens the SQLite database
from app_model.records import count_records, load_csv  #counts rows, copies the CSV into the database
from app_model.schema import create_user_table     #creates the users table if missing
from app_model.session import init_session, log_in, log_out  #remember who is logged in
from app_model.users import create_lockout_table, get_user, login_user, register_user  #user checks and lockout

#The CSV that fetch_data.py saved. It is on GitHub, so the deployed app can load it too.
CSV_FILE = Path(__file__).parent / "DATA" / "raw.csv"


def ensure_data(conn):
    """Fill the records table from raw.csv, but only if it is empty or missing."""
    try:
        has_rows = count_records(conn) > 0
    except Exception:  #the records table does not exist yet
        has_rows = False
    if not has_rows and CSV_FILE.exists():
        load_csv(conn, CSV_FILE)


#Page title and a wide layout.
#This must be the first Streamlit command on the page.
st.set_page_config(page_title="Repo Tracker App", layout="wide")

#Streamlit reruns this whole file every time the user clicks something, so first make sure the login values exist in st.session_state.
init_session()

#Open the database and make sure the tables exist so registering and logging in have somewhere to save and look up users.
conn = connect_database()
create_user_table(conn)
create_lockout_table(conn)  #table that remembers failed logins (for the 3-minute lock)
ensure_data(conn)           #on a fresh start (like when deployed) the data is loaded from raw.csv

st.title("Repo Tracker App")

#st.session_state["logged_in"] is True after a successful login.
#This decides which version of the page the user sees.
if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard**, **Manage** and **Ask AI**.")

    if st.button("Log out"):
        log_out()    #clear the login values from session_state
        st.rerun()   #run the page again so the login forms appear
else:
    #Two tabs: whatever is inside "with login_tab:" shows in the first tab and "with register_tab:" shows in the second.
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    with login_tab:
        #A form waits until the button is pressed before anything runs
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")  #hides the characters
            submitted = st.form_submit_button("Log in")  #True only on the run after a click

        if submitted:
            #login_user refuses if the account is locked, checks the password against the stored bcrypt hash,
            #and counts wrong passwords (3 wrong locks the account for 3 minutes).
            #It returns two things: ok (True/False) and a message to show.
            ok, message = login_user(conn, username, password)
            if ok:
                #Get the user's row from the database so we can read their details
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])
                st.rerun()  #reload the page, which now shows the logged-in view
            else:
                st.error(message)  #for example "Wrong username or password. 2 attempt(s) left."

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")  #typed twice to avoid typos
            registered = st.form_submit_button("Register")

        if registered:
            #Check the two passwords match before touching the database
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                #register_user checks the rules (such as the 8-character minimum), hashes the password with bcrypt and saves the new user.
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

#Close the database connection at the end of every run
conn.close()