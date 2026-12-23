"""Tests for accounts and login."""
import pytest

import auth
from records import AccessDenied

PASSWORD = "Correct-Pass1"


@pytest.fixture
def db_with_login(db, admin):
    auth.create_user(db, admin, "lecturer1", PASSWORD, "lecturer")
    return db


def fail_login(db, times, username="lecturer1"):
    for _ in range(times):
        with pytest.raises(auth.LoginError, match="Invalid"):
            auth.login(db, username, "wrong")


# Normal cases
def test_correct_details_log_in(db_with_login):
    user = auth.login(db_with_login, "lecturer1", PASSWORD)
    assert user == {"username": "lecturer1", "role": "lecturer",
                    "student_id": None}


def test_password_is_not_stored_as_text(db_with_login):
    row = db_with_login.execute("SELECT password_hash FROM users").fetchone()
    assert PASSWORD not in row["password_hash"]


def test_admin_can_unlock_an_account(db_with_login, admin):
    fail_login(db_with_login, 5)
    auth.unlock_user(db_with_login, admin, "lecturer1")
    assert auth.login(db_with_login, "lecturer1", PASSWORD)


# Boundary cases
def test_four_wrong_attempts_do_not_lock(db_with_login):
    fail_login(db_with_login, 4)
    assert auth.login(db_with_login, "lecturer1", PASSWORD)


def test_five_wrong_attempts_lock_the_account(db_with_login):
    fail_login(db_with_login, 5)
    with pytest.raises(auth.LoginError, match="locked"):
        auth.login(db_with_login, "lecturer1", PASSWORD)


def test_password_length_limit(db, admin):
    with pytest.raises(ValueError, match="8 characters"):
        auth.create_user(db, admin, "short", "1234567", "lecturer")
    auth.create_user(db, admin, "exact", "12345678", "lecturer")
    assert auth.login(db, "exact", "12345678")


# Invalid cases
def test_unknown_user_takes_the_same_work(db_with_login, monkeypatch):
    calls = []
    original = auth.hash_password

    def counted(*args):
        calls.append(1)
        return original(*args)

    monkeypatch.setattr(auth, "hash_password", counted)
    fail_login(db_with_login, 1)
    known = len(calls)
    fail_login(db_with_login, 1, username="nobody")
    assert len(calls) - known == known == 1


@pytest.mark.parametrize("username, role, student_id", [
    ("", "lecturer", None),
    ("new", "manager", None),
    ("new", "student", "S999"),
    ("new", "student", None),
    ("lecturer1", "lecturer", None),
])
def test_invalid_account_details(db_with_login, admin, username, role,
                                 student_id):
    with pytest.raises(ValueError):
        auth.create_user(db_with_login, admin, username, PASSWORD, role,
                         student_id)


def test_only_admin_manages_accounts(db_with_login, lecturer):
    with pytest.raises(AccessDenied):
        auth.create_user(db_with_login, lecturer, "new", PASSWORD, "admin")
    with pytest.raises(AccessDenied):
        auth.unlock_user(db_with_login, lecturer, "lecturer1")


def test_unlock_unknown_user(db, admin):
    with pytest.raises(ValueError, match="not found"):
        auth.unlock_user(db, admin, "nobody")
