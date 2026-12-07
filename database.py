# database.py
# Author: Zenobia Thomas

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_repair(db_file, ticket_id):
    return query_one(db_file, "SELECT * FROM repairs WHERE ticket_id = ?", (ticket_id,))


def find_part(db_file, name):
    return query_one(db_file, "SELECT * FROM parts WHERE name = ?", (name,))


def part_names(db_file):
    """Return the names of all bike parts."""
    rows = query_all(db_file, "SELECT name FROM parts ORDER BY name", ())
    return [row["name"] for row in rows]


def add_change_request(db_file, ticket_id, new_value):
    return change(
        db_file,
        """INSERT INTO change_requests
        (ticket_id, new_value, status)
        VALUES (?, ?, ?)""",
        (ticket_id, new_value, "waiting"),
    )


def find_request(db_file, number):
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    return query_all(
        db_file, "SELECT * FROM change_requests WHERE status = ?", ("waiting",)
    )


def approve_request(db_file, number):
    request = find_request(db_file, number)

    if request is None or request["status"] != "waiting":
        return False

    change(
        db_file,
        "UPDATE repairs SET pickup_date = ? WHERE ticket_id = ?",
        (request["new_value"], request["ticket_id"]),
    )

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("approved", number),
    )

    return True


def reject_request(db_file, number):
    request = find_request(db_file, number)

    if request is None or request["status"] != "waiting":
        return False

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )

    return True


def all_repairs(db_file):
    return query_all(db_file, "SELECT * FROM repairs", ())


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS parts")
    conn.execute("DROP TABLE IF EXISTS repairs")
    conn.commit()
    conn.close()
    create_tables(db_file)


def repairs_by_status(db_file):
    """Return how many repairs have each status."""
    sql = "SELECT status, COUNT(*) AS repairs FROM repairs GROUP BY status ORDER BY status"
    return query_all(db_file, sql, ())


def set_part_stock(db_file, name, stock):
    """Set how many of one bike part are in stock."""
    change(db_file, "UPDATE parts SET stock = ? WHERE name = ?", (stock, name))
