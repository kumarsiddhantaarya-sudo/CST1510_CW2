"""
load_data.py - Week 10: fill the database. Safe to run again.

Run it:  python load_data.py
"""

from pathlib import Path

#These imports come from my app_model package. Each file in it has one job:
from app_model.db import connect_database            #db.py: opens the database
from app_model.records import count_records, load_csv  #records.py: copies the CSV in, counts rows
from app_model.schema import create_user_table       #schema.py: creates the users table
from app_model.users import migrate_users_file       #users.py: copies users.txt into the database

#__file__ is this file. .parent is the folder it sits in (CST1510_CW2).
#So DATA_FOLDER points to CST1510_CW2/DATA, where raw.csv and users.txt are.
DATA_FOLDER = Path(__file__).parent / "DATA"


#This block only runs when I run this file directly (python load_data.py).
#It does not run if another file imports load_data.
if __name__ == "__main__":
    conn = connect_database()      #open DATA/app.db (it is created if it does not exist)
    create_user_table(conn)        #make sure the users table exists (safe if it already does)

    #copy raw.csv into the records table, but only if the file is really there
    csv_file = DATA_FOLDER / "raw.csv"
    if csv_file.exists():
        load_csv(conn, csv_file)               #copies the whole CSV into the database
        print(f"Loaded {count_records(conn)} rows into the records table.")   #count the rows to confirm
    else:
        print("DATA/raw.csv not found - run fetch_data.py first.")

    #copy the users from users.txt into the users table
    #migrate_users_file returns how many users were added, and skips ones already there
    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Moved {moved} user(s) from users.txt into the users table.")

    conn.close()                   #close the connection when finished

    #Running this twice is safe: load_csv rebuilds the table, and users already in the database are skipped