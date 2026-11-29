"""
auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt. Users are kept in DATA/users.txt, one per line: username,hash

Run it:  python auth.py
"""

from pathlib import Path #Path lets us work with file locations in a clean way

import bcrypt            #the library that hashes and checks passwords
#Where the users are stored. __file__ is this script (auth.py), .parent is the folder
#it sits in (CST1510_CW2), so this points to CST1510_CW2/DATA/users.txt on any computer.
USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")   #bcrypt only accepts bytes, so convert the text first
    salt = bcrypt.gensalt()                    #a new random salt, so every hash is different
    hashed = bcrypt.hashpw(byte_password, salt)  #mix password and salt into a one way hash
    return hashed.decode("utf-8")              #back to text so it can be written to a file


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    #Convert both to bytes. checkpw reads the salt from inside the stored hash,
    #hashes the password with it, and compares. Nothing is decrypted.
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def user_exists(username, path=USERS_FILE):
    """True if this username is already in the file."""
    if not path.exists():            #no file yet means no users, so the name can't be taken
        return False
    with open(path, "r") as file:    #"r" = read mode; the with block closes the file for us
        for line in file:            #each line looks like: username,hash
            #strip() removes the newline; split(",", 1) cuts at the first comma only,
            stored_name, _ = line.strip().split(",", 1)
            #Compare in lower case, so "Anna" and "anna" count as the same user
            if stored_name.lower() == username.lower():
                return True
    return False                     #This is if we went through every line and found no match


def register_user(username, password, path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()      #removes accidental spaces around the name

    #Rule 1: the name can't be empty, and can't contain a comma, because a comma is what separates the name from the hash in the file
    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."
    #Rule 2: the password must be at least 8 characters
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    #Rule 3: no duplicate usernames
    if user_exists(username, path):
        return False, "That username is already taken."

    #All rules passed. Make sure the DATA folder exists
    path.parent.mkdir(exist_ok=True)
    #"a" = append mode: adds a line at the end and creates the file if needed.
    #We store the username and the HASH, never the plain password.
    with open(path, "a") as file:
        file.write(f"{username},{generate_hash(password)}\n")
    return True, "Registered. You can log in now."


def login_user(username, password, path=USERS_FILE):
    """Check a username and password. Returns (True or False, a message)."""
    if path.exists():                # if the file doesn't exist, skip straight to the failure message
        with open(path, "r") as file:
            for line in file:
                stored_name, stored_hash = line.strip().split(",", 1)  #name and hash for this line
                #Look for the username, ignoring upper, lower case and extra spaces
                if stored_name.lower() == username.strip().lower():
                    #Found the user, so check the password against their hash
                    if is_valid_hash(password, stored_hash):
                        return True, "Welcome back!"
                    break            #right user, wrong password: stop searching
    #Reached for an unknown user AND for a wrong password. The message is the same on purpose, so an attacker can't use it to find out which usernames exist.
    return False, "Wrong username or password."


def main():
    """A small menu to try it out."""
    while True:                      #keep showing the menu until the user chooses Exit
        print("\n1. Register\n2. Log in\n3. Exit")
        choice = input("> ")         #input() waits for the user to type something
        if choice == "3":
            print("Goodbye!")
            break                    #leave the loop, so the program ends
        if choice in ("1", "2"):     #anything other than 1, 2 or 3 just shows the menu again
            name = input("Username: ")
            password = input("Password: ")
            if choice == "1":
                ok, message = register_user(name, password)   #unpack the two returned values
            else:
                ok, message = login_user(name, password)
            #Show "OK: " when the flag is True, "NO: " when it is False, then the message
            print(("OK: " if ok else "NO: ") + message)
#This runs main() only when you start the file directly with "python auth.py".
#When the notebook does "import auth", main() is NOT run, so the test cell can use
#the functions without the menu appearing.
if __name__ == "__main__":
    main()