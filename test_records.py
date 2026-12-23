"""Tests for profiles, grades and access rules."""
import pytest

import records


# Normal cases
def test_grade_can_be_recorded_and_updated(db, lecturer, student):
    records.record_grade(db, lecturer, "S001", "Maths", "70")
    records.record_grade(db, lecturer, "S001", "Maths", "75")
    assert records.view_results(db, student, "S001") == [("Maths", 75.0)]


def test_module_name_ignores_capital_letters(db, lecturer):
    records.record_grade(db, lecturer, "S001", "Maths", "70")
    records.record_grade(db, lecturer, "S001", "maths", "80")
    records.record_grade(db, lecturer, "S002", "MATHS", "60")
    assert records.view_results(db, lecturer, "S001") == [("Maths", 80.0)]
    assert records.view_results(db, lecturer, "S002") == [("Maths", 60.0)]


def test_student_can_update_own_email(db, student):
    records.update_own_email(db, student, "new@example.com")
    profile = records.get_profile(db, student, "S001")
    assert profile["email"] == "new@example.com"


# Boundary cases
@pytest.mark.parametrize("mark", ["0", "100"])
def test_lowest_and_highest_marks_are_accepted(db, lecturer, mark):
    records.record_grade(db, lecturer, "S001", "Maths", mark)
    assert records.view_results(db, lecturer, "S001") == [
        ("Maths", float(mark))]


# Invalid cases
@pytest.mark.parametrize("mark", ["100.1", "-0.1", "abc", "", "nan"])
def test_invalid_marks_are_rejected(db, lecturer, mark):
    with pytest.raises(ValueError):
        records.record_grade(db, lecturer, "S001", "Maths", mark)


@pytest.mark.parametrize("email", ["", "lina", "lina@", "@example.com",
                                   "li na@example.com"])
def test_invalid_emails_are_rejected(db, student, email):
    with pytest.raises(ValueError):
        records.update_own_email(db, student, email)


def test_missing_or_duplicate_student_is_rejected(db, admin):
    with pytest.raises(ValueError, match="required"):
        records.add_student(db, admin, "S003", "", "Computing", "a@b.com")
    with pytest.raises(ValueError, match="already exists"):
        records.add_student(db, admin, "S001", "Copy", "Computing",
                            "copy@example.com")


def test_student_cannot_see_another_student(db, student):
    with pytest.raises(records.AccessDenied):
        records.view_results(db, student, "S002")


@pytest.mark.parametrize("role", ["student", "admin"])
def test_only_lecturers_record_grades(db, role, request):
    user = request.getfixturevalue(role)
    with pytest.raises(records.AccessDenied):
        records.record_grade(db, user, "S001", "Maths", "100")
