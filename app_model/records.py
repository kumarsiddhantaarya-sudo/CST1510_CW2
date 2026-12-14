"""
records.py - Week 10: your API data, stored in the 'records' table.
The table is created from raw.csv, so its columns are whatever your data has.
Each row can be found by its row_id (SQLite's built-in rowid).
"""

import pandas as pd    #pandas moves whole tables between CSV files, DataFrames and SQL


TABLE = "records"


def load_csv(conn, csv_path):
    """Copy a CSV file into the records table (replacing what was there). Returns the number of rows."""
    df = pd.read_csv(csv_path)                                  #read raw.csv into a DataFrame (a table in memory)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)    #one line copies the whole DataFrame into SQL
    #if_exists="replace" = delete the old table and rebuild it, so running again does not duplicate rows
    #index=False = do not add pandas' own 0, 1, 2 row numbers as an extra column
    return len(df)                                              #how many rows were loaded


def get_columns(conn):
    """The column names of the records table."""
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")    #LIMIT 0 asks for no rows at all, we only want the column info
    #cur.description lists the columns of the last query. The first item of each is the column name
    return [column[0] for column in cur.description]


def get_all_records(conn):
    """Every row, as a table, with a row_id column at the front."""
    #rowid is SQLite's own hidden row number. "AS row_id" renames it, so we can find a row again to edit or delete it
    #The * adds all the other columns after it
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {TABLE}", conn)    #read_sql gives the result as a DataFrame


def count_records(conn):
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")    #COUNT(*) = how many rows are in the table
    return cur.fetchone()[0]                        #fetchone() gives a tuple like (500,), so [0] takes just the number


def _check_column(conn, column):
    """A ? can protect a value but not a column NAME, so names are checked against the real list."""
    # he underscore at the start means this is a helper, used only inside this file
    #Column names go straight into the SQL text, so someone could type something harmful.
    #We only allow names that are really in the table.
    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")    #stops anything like "x; DROP TABLE users"


def search_records(conn, column, text):
    """Rows where a column contains some text."""
    _check_column(conn, column)    #check the column name first, because it goes into the SQL text
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
    #LIKE with % on both sides means "contains". The text goes in through ?, so it is safe
    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, values):
    """INSERT one row. 'values' is a dictionary {column: value}."""
    for column in values:
        _check_column(conn, column)              #check every column name the caller gave
    names = ", ".join(values)                    #joins the column names, e.g. "name, stars"
    marks = ", ".join("?" for _ in values)       #one ? for each value, e.g. "?, ?"
    cur = conn.cursor()
    #the column names and ? marks are built into the SQL, the real values are passed separately
    cur.execute(f"INSERT INTO {TABLE} ({names}) VALUES ({marks})", tuple(values.values()))
    conn.commit()                                #save the new row


def update_record(conn, row_id, column, value):
    """UPDATE one value in one row. Returns how many rows changed (0 if the row_id does not exist)."""
    _check_column(conn, column)                  #the column name goes into the SQL text, so check it
    cur = conn.cursor()
    # WHERE rowid = ? makes sure only that one row is changed
    cur.execute(f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?", (value, row_id))
    conn.commit()
    return cur.rowcount                          #how many rows were really changed (0 or 1)


def delete_record(conn, row_id):
    """DELETE one row. Returns how many rows were deleted."""
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))    #WHERE keeps it to one row
    conn.commit()
    return cur.rowcount                          #1 if a row was deleted, 0 if the row_id did not exist