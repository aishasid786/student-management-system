"""Logic layer: profiles and grades, with the access rules for each role.

In every function, "user" is the person who is logged in: a dictionary
with "role" and "student_id" (None for staff).
"""


class AccessDenied(Exception):
    """The user's role does not allow this action."""


def require(user, *roles):
    """Raise AccessDenied unless the user has one of the given roles."""
    if user["role"] not in roles:
        raise AccessDenied(f"A {user['role']} account cannot do this.")


def check_can_view(user, student_id):
    """Raise AccessDenied if a student asks for someone else's record."""
    if user["role"] == "student" and user["student_id"] != student_id:
        raise AccessDenied("You can only view your own record.")


def check_email(email):
    """Raise ValueError if the text does not look like an email address."""
    name, _, domain = email.partition("@")
    if not name or "." not in domain or " " in email:
        raise ValueError("Please enter a valid email address.")


def get_profile(db, user, student_id):
    """
    Read one student's profile.

    Returns:
        dict: student_id, name, programme and email.

    Raises:
        AccessDenied: A student asks for another student's profile.
        ValueError: The student does not exist.
    """
    check_can_view(user, student_id)
    student = db.execute("SELECT * FROM students WHERE student_id = ?",
                         (student_id,)).fetchone()
    if student is None:
        raise ValueError(f"Student {student_id} was not found.")
    return dict(student)


def add_student(db, user, student_id, name, programme, email):
    """Add a student. Only administrators may do this."""
    require(user, "admin")
    if not (student_id and name and programme):
        raise ValueError("ID, name and programme are required.")
    check_email(email)
    if db.execute("SELECT 1 FROM students WHERE student_id = ?",
                  (student_id,)).fetchone():
        raise ValueError(f"Student {student_id} already exists.")
    with db:
        db.execute("INSERT INTO students VALUES (?, ?, ?, ?)",
                   (student_id, name, programme, email))


def update_own_email(db, user, email):
    """Change the email address of the student who is logged in."""
    require(user, "student")
    check_email(email)
    with db:
        db.execute("UPDATE students SET email = ? WHERE student_id = ?",
                   (email, user["student_id"]))


def existing_module_name(db, module):
    """
    Return the spelling that is already used for a module.

    "maths" and "Maths" are the same module, so the first spelling is
    kept. A new module name is returned without a change.
    """
    row = db.execute("SELECT module FROM grades "
                     "WHERE module = ? COLLATE NOCASE LIMIT 1",
                     (module,)).fetchone()
    return row["module"] if row else module


def record_grade(db, user, student_id, module, mark):
    """
    Save a grade, or replace the old one for the same module.

    Args:
        db (sqlite3.Connection): Open database.
        user (dict): The person who is logged in. Must be a lecturer.
        student_id (str): The student who receives the grade.
        module (str): Module name. Capital letters do not matter.
        mark (str or float): A number from 0 to 100.

    Raises:
        AccessDenied: The user is not a lecturer.
        ValueError: The student, module or mark is not valid.
    """
    require(user, "lecturer")
    get_profile(db, user, student_id)
    try:
        mark = float(mark)
    except ValueError:
        raise ValueError("The mark must be a number.") from None
    if not module or not 0 <= mark <= 100:
        raise ValueError("Enter a module name and a mark from 0 to 100.")
    module = existing_module_name(db, module)
    with db:
        db.execute("INSERT INTO grades VALUES (?, ?, ?) "
                   "ON CONFLICT(student_id, module) "
                   "DO UPDATE SET mark = excluded.mark",
                   (student_id, module, mark))


def view_results(db, user, student_id):
    """Return a student's grades as a list of (module, mark)."""
    get_profile(db, user, student_id)
    rows = db.execute("SELECT module, mark FROM grades "
                      "WHERE student_id = ? ORDER BY module", (student_id,))
    return [(row["module"], row["mark"]) for row in rows]
