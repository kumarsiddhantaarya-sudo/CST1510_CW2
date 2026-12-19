import streamlit as st
import pandas as pd
import bcrypt
import json
import os
import time

st.set_page_config(page_title="Student Marks")

USERS_FILE = "users.json"
STUDENTS_FILE = "students.json"
LOCKS_FILE = "locks.json"
MAX_ATTEMPTS = 3
COOLDOWN_SECONDS = 180

def load_json(filename):
    if os.path.exists(filename):
        with open(filename, "r") as f:
            return json.load(f)
    return {}

def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f)

@st.cache_data
def make_df(students):
    return pd.DataFrame(students)

if "users" not in st.session_state:
    st.session_state.users = load_json(USERS_FILE)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_user" not in st.session_state:
    st.session_state.current_user = ""

if "adding" not in st.session_state:
    st.session_state.adding = False


def register(username, password):
    if username in st.session_state.users:
        return False
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    st.session_state.users[username] = hashed.decode()
    save_json(USERS_FILE, st.session_state.users)
    return True

def login(username, password):
    hashed = st.session_state.users.get(username)
    if hashed is None:
        return False
    return bcrypt.checkpw(password.encode(), hashed.encode())

st.title("Student Marks")

if not st.session_state.logged_in:
    left, right = st.columns(2)

    with left:
        st.header("Log in")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_submitted = st.form_submit_button("Log in")

    with right:
        st.header("Register")
        with st.expander("New here? Click to register"):
            with st.form("register_form"):
                new_username = st.text_input("Choose a username")
                new_password = st.text_input("Choose a password", type="password")
                submitted = st.form_submit_button("Register")

    if submitted:
        if new_username == "" or new_password == "":
            st.error("Please fill in both boxes.")
        elif register(new_username, new_password):
            st.success(f"Registered {new_username}. You can now log in.")
        else:
            st.error("That username is already taken.")

    if login_submitted:
        locks = load_json(LOCKS_FILE)
        info = locks.get(username, {"attempts": 0, "locked_until": 0})
        now = time.time()

        if info["locked_until"] > now:
            remaining = int(info["locked_until"] - now)
            minutes, seconds = divmod(remaining, 60)
            st.error(f"This account is locked. Try again in {minutes}m {seconds}s.")
        elif login(username, password):
            locks[username] = {"attempts": 0, "locked_until": 0}
            save_json(LOCKS_FILE, locks)
            st.session_state.logged_in = True
            st.session_state.current_user = username
            st.rerun()
        else:
            info["attempts"] += 1
            if info["attempts"] >= MAX_ATTEMPTS:
                info["attempts"] = 0
                info["locked_until"] = now + COOLDOWN_SECONDS
                st.error("Too many failed attempts. This account is locked for 3 minutes.")
            else:
                left_tries = MAX_ATTEMPTS - info["attempts"]
                st.error(f"Incorrect login. {left_tries} attempt(s) left.")
            locks[username] = info
            save_json(LOCKS_FILE, locks)

else:
    user = st.session_state.current_user
    all_students = load_json(STUDENTS_FILE)
    my_students = all_students.get(user, [])

    st.sidebar.title("Menu")
    st.sidebar.write(f"Logged in as {user}")

    if st.sidebar.button("Log out"):
        st.session_state.logged_in = False
        st.session_state.current_user = ""
        st.session_state.adding = False
        st.rerun()

    if len(my_students) > 0:
        df = make_df(my_students)

        st.sidebar.title("Filters")
        modules = sorted(df["module"].unique())
        chosen = st.sidebar.multiselect("Modules", modules, default=modules)
        minimum = st.sidebar.number_input("Minimum marks", min_value=0, max_value=100, value=0, step=1)

    if st.button("Add student"):
        st.session_state.adding = True

    if st.session_state.adding:
        st.header("Enter Student Name")
        name = st.text_input("Name")

        st.header("Pick a Module")
        choice = st.selectbox("MODULE", ["CST1500", "CST1510", "OTHER"])
        if choice == "OTHER":
            st.write("There is no other Module Available right now")

        st.header("Select Marks")
        count = st.slider("MARKS", 0, 100, 50)

        if st.button("Save student"):
            if name == "":
                st.warning("Please enter a name first.")
            elif choice == "OTHER":
                st.warning("Please pick a real module.")
            else:
                my_students.append(
                    {"name": name, "module": choice, "marks": count}
                )
                all_students[user] = my_students
                save_json(STUDENTS_FILE, all_students)
                st.session_state.adding = False
                st.rerun()

    st.header("Results")

    if len(my_students) == 0:
        st.info("No students added yet.")
    else:
        filtered = df[df["module"].isin(chosen) & (df["marks"] >= minimum)]

        if filtered.empty:
            st.warning("No students match these filters.")
        else:
            col1, col2, col3 = st.columns(3)
            col1.metric("Students shown", len(filtered))
            col2.metric("Average marks", round(filtered["marks"].mean(), 1))
            col3.metric("Highest marks", filtered["marks"].max())

            tab_chart, tab_table = st.tabs(["Chart", "Table"])
            tab_chart.bar_chart(filtered.set_index("name")["marks"])
            tab_table.dataframe(filtered, hide_index=True)
