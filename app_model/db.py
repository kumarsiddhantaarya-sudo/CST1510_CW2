"""
db.py - Week 10: how the rest of the project connects to the database.
"""

import sqlite3                 #Pythons built in module for working with SQLite databases
from pathlib import Path       #Path lets us build file locations that work on any computer

#__file__ is this file (db.py). .parent = the app_model folder, .parent.parent = CST1510_CW2.
#so the database lives at CST1510_CW2/DATA/app.db.
DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open the database file (it is created if it does not exist) and return the connection."""
    #Make sure the DATA folder exists. exist_ok=True means "no error if it is already there".
    path.parent.mkdir(exist_ok=True)
    #connect() opens the file, or creates a new empty database if the file is missing.
    #Every other file in the project calls this function to get its connection.
    return sqlite3.connect(path)