"""Tests for the class report."""
import pytest

import records
import reports


def test_report_results(db, admin, lecturer):
    records.add_student(db, admin, "S003", "Mei Chen", "Computing",
                        "mei@example.com")
    records.record_grade(db, lecturer, "S001", "Maths", "50")
    records.record_grade(db, lecturer, "S002", "Maths", "49.9")
    results = [row["Result"] for row in reports.class_report(db, lecturer)]
    assert results == ["Pass", "Fail", "No grades"]


def test_report_is_saved(db, admin, tmp_path):
    path = tmp_path / "report.csv"
    reports.save_report(reports.class_report(db, admin), path)
    lines = path.read_text().splitlines()
    assert lines[0] == "ID,Name,Modules,Average,Result"
    assert len(lines) == 3


def test_student_cannot_create_report(db, student):
    with pytest.raises(records.AccessDenied):
        reports.class_report(db, student)
