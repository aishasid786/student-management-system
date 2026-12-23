"""Creates a fresh database with invented people, for demonstration only."""
import os

import auth
import records
from database import connect

ADMIN = {"role": "admin", "student_id": None}
LECTURER = {"role": "lecturer", "student_id": None}


def create_demo(path="college.db"):
    """Replace the database file with demonstration data."""
    if os.path.exists(path):
        os.remove(path)
    db = connect(path)
    records.add_student(db, ADMIN, "S001", "Lina Haddad", "Data Science",
                        "lina@example.com")
    records.add_student(db, ADMIN, "S002", "Omar Saleh", "Computing",
                        "omar@example.com")
    for student_id, module, mark in [
        ("S001", "Programming", 88), ("S001", "Statistics", 94),
        ("S002", "Programming", 52), ("S002", "Statistics", 38),
    ]:
        records.record_grade(db, LECTURER, student_id, module, mark)

    auth.create_user(db, ADMIN, "admin", "Demo-Admin1", "admin")
    auth.create_user(db, ADMIN, "lecturer", "Demo-Lecturer1", "lecturer")
    auth.create_user(db, ADMIN, "lina", "Demo-Student1", "student", "S001")
    db.close()


if __name__ == "__main__":
    create_demo()
    print("Demo database created.")
