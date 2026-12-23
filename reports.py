"""Logic layer: class report."""
import csv

from records import require

PASS_MARK = 50
COLUMNS = ["ID", "Name", "Modules", "Average", "Result"]


def result_for(average):
    """Return "Pass", "Fail" or "No grades" for an average (or None)."""
    if average is None:
        return "No grades"
    return "Pass" if average >= PASS_MARK else "Fail"


def class_report(db, user):
    """
    Create the class report. Lecturers and administrators only.

    Returns:
        list: One dictionary per student, with the keys in COLUMNS.
    """
    require(user, "lecturer", "admin")
    rows = db.execute("SELECT s.student_id, s.name, "
                      "COUNT(g.mark) AS modules, AVG(g.mark) AS average "
                      "FROM students s "
                      "LEFT JOIN grades g ON g.student_id = s.student_id "
                      "GROUP BY s.student_id ORDER BY s.student_id")
    report = []
    for row in rows:
        average = row["average"]
        report.append({
            "ID": row["student_id"],
            "Name": row["name"],
            "Modules": row["modules"],
            "Average": "-" if average is None else f"{average:.1f}",
            "Result": result_for(average),
        })
    return report


def save_report(report, path):
    """Save the report as a CSV file. Raises OSError if it cannot."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, COLUMNS)
        writer.writeheader()
        writer.writerows(report)
