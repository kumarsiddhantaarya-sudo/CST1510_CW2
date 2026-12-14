"""
users.py - Week 10: everything about users, now stored in the database.

generate_hash and is_valid_hash are the Week 9 functions, unchanged.
register_user and login_user keep the same shape: they return (True or False, message).
"""

import sqlite3     #lets us catch the database errors (like a duplicate username)
import bcrypt      #library that hashes passwords safely


# ---- passwords (Week 9) ------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    #A hash is a scrambled version of the password that cannot be turned back.
    #We store the hash, so even if someone sees the database, they do not see real passwords.
    byte_password = password.encode("utf-8")      #bcrypt needs bytes, not normal text, so we convert
    salt = bcrypt.gensalt()                       #a random value mixed in, so two users with the same password get different hashes
    hashed = bcrypt.hashpw(byte_password, salt)   #this does the actual hashing
    return hashed.decode("utf-8")                 #convert back to text so it can be saved in a TEXT column


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    #We cannot "unscramble" the hash. Instead, checkpw scrambles the typed password
    #the same way and checks whether the result matches the stored hash.
    #Both values are converted to bytes first, because checkpw needs bytes.
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ---- SQL: create, read, update, delete ---------------------------------
#Every query uses ? placeholders. The values are passed separately, so user input can never run as SQL code (this stops SQL injection).

def add_user(conn, username, password_hash, role="user"):
    """INSERT one user. Raises sqlite3.IntegrityError if the username is taken."""
    cur = conn.cursor()                        #the cursor runs the SQL for us
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),       #each ? is replaced by one value, in order
    )
    conn.commit()                              #saves the new row. Without this, it would be lost
    #role="user" in the function line means: if nobody gives a role, use "user"
    #The UNIQUE rule in the table is what raises the IntegrityError for a duplicate username


def get_user(conn, username):
    """SELECT one user: (id, username, password_hash, role), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))   #find the row with this username
    return cur.fetchone()                      #gives one row, or None if the user does not exist
    #(username,) has a comma because a tuple with one item needs it


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")         #no WHERE, so we get every row
    return cur.fetchall()                      #a list of all rows


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    #SET changes the role. WHERE makes sure only this one user is changed
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()                              #save the change


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))   #WHERE keeps it to one user
    conn.commit()                              #save the change


# ---- register and log in (Week 9, now using the database) --------------

def register_user(conn, username, password):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()                #remove spaces at the start and end of the name
    if username == "":                         #check 1: the username cannot be empty
        return False, "Username cannot be empty."
    if len(password) < 8:                      # check 2: the password must be at least 8 characters
        return False, "Password must be at least 8 characters."
    try:
        #hash the password first, so only the hash is ever stored
        add_user(conn, username, generate_hash(password))
    except sqlite3.IntegrityError:             #this runs if the UNIQUE rule on username is broken
        #We do not search for a duplicate first. We just try the INSERT and let the database tell us if the name is taken.
        return False, "That username is already taken."
    return True, "Registered. You can log in now."   #only reached if nothing went wrong


def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    user = get_user(conn, username.strip())    #look the user up in the database
    #user[2] is the password_hash, because the columns are: id (0), username (1), password_hash (2), role (3)
    #"user is not None" makes sure the user exists before we try to read user[2]
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    #The same message is used for an unknown username and for a wrong password, so an attacker cannot tell which one was wrong.
    return False, "Wrong username or password."


def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():                      #if the file is not there, there is nothing to move
        return 0
    added = 0                                  #counts how many users we really added
    with open(path, "r") as file:              #"with" closes the file for us when we finish
        for line in file:                      #read the file one line at a time
            #each line looks like: username,hash
            #strip() removes the newline, split(",", 1) cuts at the FIRST comma only,
            #so the hash stays whole even if it contains a comma
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:   #only add users who are not in the database yet
                add_user(conn, name, password_hash)
                added += 1
    return added                               #load_data.py prints this number
    #Because existing users are skipped, running load_data.py twice does not create duplicates