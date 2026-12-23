"""Data layer: creates the tables and opens the database."""
import sqlite3

TABLES = """
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    programme  TEXT NOT NULL,
    email      TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
    username       TEXT PRIMARY KEY,
    password_hash  TEXT NOT NULL,
    role           TEXT NOT NULL
                   CHECK (role IN ('student', 'lecturer', 'admin')),
    student_id     TEXT REFERENCES students(student_id),
    wrong_attempts INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS grades (
    student_id TEXT NOT NULL REFERENCES students(student_id),
    module     TEXT NOT NULL,
    mark       REAL NOT NULL CHECK (mark BETWEEN 0 AND 100),
    PRIMARY KEY (student_id, module)
);
"""


def connect(path="college.db"):
    """
    Open the database and create the tables if they do not exist.

    Args:
        path (str): Database file, or ":memory:" for a temporary database.

    Returns:
        sqlite3.Connection: An open connection. The caller must close it.

    Raises:
        sqlite3.DatabaseError: The file exists but is not a database.
    """
    db = sqlite3.connect(path)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(TABLES)
    except sqlite3.DatabaseError:
        db.close()
        raise
    return db
