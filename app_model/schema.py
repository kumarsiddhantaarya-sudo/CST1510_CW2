"""
schema.py - Week 10: create the tables.
"""


def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor() #a cursor is the object that runs SQL statements

    #id is a unique number for each user, filled in automatically (PRIMARY KEY, AUTOINCREMENT)
    #username is required (NOT NULL), no duplicates (UNIQUE), capitals ignored (COLLATE NOCASE)
    #password_hash is required (NOT NULL), stores the hash, never the real password
    #role is optional, becomes 'user' if not given (DEFAULT)
    #IF NOT EXISTS means this is safe to run again and it will not crash or wipe the table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user'
        )
    """)
    conn.commit()    #save the change to the database file