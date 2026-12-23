"""Tests for the menus: complete sessions, as a user would type them."""
import pytest

import main
from demo_data import create_demo

ADMIN = ["admin", "Demo-Admin1"]
LECTURER = ["lecturer", "Demo-Lecturer1"]
STUDENT = ["lina", "Demo-Student1"]


@pytest.fixture
def session(tmp_path, monkeypatch, capsys):
    """Return a function that types the answers and returns the screen."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.stdin.isatty", lambda: False, raising=False)
    create_demo()

    def run(*answers):
        remaining = iter(answers)

        def fake_input(prompt=""):
            print(prompt, end="")
            try:
                answer = next(remaining)
            except StopIteration:
                raise EOFError from None
            if answer == "Ctrl+C":
                raise KeyboardInterrupt
            return answer

        monkeypatch.setattr("builtins.input", fake_input)
        main.main()
        return capsys.readouterr().out

    return run


# Normal cases
def test_student_session(session):
    screen = session(*STUDENT, "1", "2", "3", "new@example.com", "0")
    assert "Lina Haddad" in screen
    assert "Average       : 91.0" in screen
    assert "Email updated." in screen
    assert "Demo-Student1" not in screen


def test_lecturer_session(session, tmp_path):
    screen = session(*LECTURER, "1", "S002", "statistics", "60",
                     "2", "S002", "3", "0")
    assert "Grade saved." in screen
    assert "Average       : 56.0" in screen
    assert (tmp_path / "class_report.csv").exists()


def test_new_student_can_log_in_and_has_no_grades(session):
    session(*ADMIN, "1", "S003", "Mei Chen", "Computing", "mei@example.com",
            "5", "mei", "student", "S003", "Mei-Pass-1", "0")
    screen = session("mei", "Mei-Pass-1", "2", "0")
    assert "No grades recorded yet." in screen


def test_admin_unlocks_login(session):
    for _ in range(5):
        session("lina", "wrong")
    assert "locked" in session(*STUDENT)
    session(*ADMIN, "6", "lina", "0")
    assert "Welcome, lina" in session(*STUDENT, "0")


# Invalid cases
def test_wrong_menu_choice_and_wrong_data(session):
    screen = session(*LECTURER, "9", "1", "S001", "Maths", "abc", "0")
    assert "choose a number from the menu" in screen
    assert "The mark must be a number." in screen


@pytest.mark.parametrize("answers", [[], STUDENT, STUDENT + ["Ctrl+C"]])
def test_closed_session_ends_politely(session, answers):
    assert "Session ended." in session(*answers)


def test_report_file_that_cannot_be_saved(session, tmp_path):
    (tmp_path / "class_report.csv").mkdir()
    screen = session(*LECTURER, "3", "0")
    assert "could not be saved" in screen
    assert "Goodbye." in screen


def test_damaged_database_file(session, tmp_path):
    (tmp_path / "college.db").write_text("this is not a database file")
    assert "could not be opened" in session()
