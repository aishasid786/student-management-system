"""Shared test set-up: a small database and the three kinds of user."""
import pytest

import auth
import records
from database import connect


@pytest.fixture(autouse=True)
def fast_hashing(monkeypatch):
    """Use fewer rounds so that the tests are quick."""
    monkeypatch.setattr(auth, "ROUNDS", 1_000)


@pytest.fixture
def admin():
    return {"role": "admin", "student_id": None}


@pytest.fixture
def lecturer():
    return {"role": "lecturer", "student_id": None}


@pytest.fixture
def student():
    return {"role": "student", "student_id": "S001"}


@pytest.fixture
def db(admin):
    """A temporary database with two students."""
    db = connect(":memory:")
    records.add_student(db, admin, "S001", "Lina Haddad", "Data Science",
                        "lina@example.com")
    records.add_student(db, admin, "S002", "Omar Saleh", "Computing",
                        "omar@example.com")
    yield db
    db.close()
