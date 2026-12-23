"""User interface: login screen and a simple menu for each role."""
import sqlite3
import sys
from getpass import getpass

import auth
import records
import reports
from database import connect

REPORT_FILE = "class_report.csv"


def ask(prompt, secret=False):
    """
    Read one line from the user, without spaces at the ends.

    When the input comes from a file or a test, the answer is printed so
    that the session can be followed. Passwords are never printed.
    """
    if sys.stdin.isatty():
        return (getpass if secret else input)(prompt).strip()
    value = input(prompt).strip()
    print("********" if secret else value)
    return value


def show_profile(db, user):
    """Display a profile: the student's own, or one chosen by staff."""
    student_id = user["student_id"] or ask("Student ID: ")
    profile = records.get_profile(db, user, student_id)
    for name, value in profile.items():
        print(f"  {name:<11}: {value}")


def show_results(db, user):
    """Display the grades and the average of one student."""
    student_id = user["student_id"] or ask("Student ID: ")
    results = records.view_results(db, user, student_id)
    if not results:
        print("  No grades recorded yet.")
        return
    for module, mark in results:
        print(f"  {module:<14}: {mark:g}")
    average = sum(mark for _, mark in results) / len(results)
    print(f"  {'Average':<14}: {average:.1f}")


def change_email(db, user):
    """Let a student change their own email address."""
    records.update_own_email(db, user, ask("New email: "))
    print("  Email updated.")


def enter_grade(db, user):
    """Let a lecturer record a grade."""
    records.record_grade(db, user, ask("Student ID: "), ask("Module: "),
                         ask("Mark (0-100): "))
    print("  Grade saved.")


def new_student(db, user):
    """Let an administrator add a student."""
    student_id = ask("Student ID: ")
    records.add_student(db, user, student_id, ask("Name: "),
                        ask("Programme: "), ask("Email: "))
    print(f"  Student {student_id} added.")


def new_login(db, user):
    """Let an administrator create a login account."""
    username = ask("New username: ")
    role = ask("Role (student, lecturer, admin): ").lower()
    student_id = ask("Student ID: ") if role == "student" else None
    password = ask("Password: ", secret=True)
    auth.create_user(db, user, username, password, role, student_id)
    print(f"  Login {username} created.")


def unlock_login(db, user):
    """Let an administrator unlock an account."""
    username = ask("Username to unlock: ")
    auth.unlock_user(db, user, username)
    print(f"  {username} can log in again.")


def show_report(db, user):
    """Display the class report and save it as a CSV file."""
    report = reports.class_report(db, user)
    for row in report:
        print(f"  {row['ID']:<6}{row['Name']:<16}{row['Modules']:<4}"
              f"{row['Average']:<7}{row['Result']}")
    try:
        reports.save_report(report, REPORT_FILE)
    except OSError:
        print(f"  Error: {REPORT_FILE} could not be saved. "
              "Close the file if it is open and try again.")
    else:
        print(f"  Saved as {REPORT_FILE}")


MENUS = {
    "student": [
        ("View my profile", show_profile),
        ("View my results", show_results),
        ("Change my email", change_email),
    ],
    "lecturer": [
        ("Record a grade", enter_grade),
        ("View student results", show_results),
        ("Class report", show_report),
    ],
    "admin": [
        ("Add a student", new_student),
        ("View a profile", show_profile),
        ("View student results", show_results),
        ("Class report", show_report),
        ("Create a login", new_login),
        ("Unlock a login", unlock_login),
    ],
}


def run_menu(db, user):
    """Show the menu for the user's role until they log out."""
    menu = MENUS[user["role"]]
    actions = {str(n): action for n, (_, action) in enumerate(menu, 1)}
    while True:
        print()
        for number, (title, _) in enumerate(menu, 1):
            print(f"{number}. {title}")
        print("0. Log out")
        choice = ask("Choose: ")
        if choice == "0":
            print("Goodbye.")
            return
        if choice not in actions:
            print("  Please choose a number from the menu.")
            continue
        try:
            actions[choice](db, user)
        except (ValueError, records.AccessDenied) as error:
            print("  Error:", error)


def main():
    """Open the database, log the user in and run the menu."""
    print("=== STUDENT MANAGEMENT SYSTEM ===")
    try:
        db = connect()
    except sqlite3.DatabaseError:
        print("Error: the database file college.db could not be opened.")
        return
    try:
        username = ask("Username: ")
        user = auth.login(db, username, ask("Password: ", secret=True))
        print(f"Welcome, {user['username']} ({user['role']})")
        run_menu(db, user)
    except auth.LoginError as error:
        print("Error:", error)
    except (EOFError, KeyboardInterrupt):
        print("\nSession ended.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
