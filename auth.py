"""Logic layer: accounts, password hashing and login."""
import hashlib
import hmac
import os

from records import get_profile, require

ROLES = ("student", "lecturer", "admin")
ROUNDS = 600_000
MAX_ATTEMPTS = 5
MIN_PASSWORD_LENGTH = 8


class LoginError(Exception):
    """Login was refused."""


def hash_password(password, salt=None):
    """
    Turn a password into a salted hash that is safe to store.

    Args:
        password (str): The password as typed by the user.
        salt (bytes): Existing salt, or None to create a new random one.

    Returns:
        str: The salt and the hash, separated by "$".
    """
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ROUNDS)
    return f"{salt.hex()}${digest.hex()}"


def password_matches(password, stored):
    """Return True if the password belongs to the stored hash."""
    salt = bytes.fromhex(stored.split("$")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


def create_user(db, user, username, password, role, student_id=None):
    """
    Create a login account. Only administrators may do this.

    Args:
        db (sqlite3.Connection): Open database.
        user (dict): The person who is logged in.
        username (str): New username.
        password (str): New password, at least 8 characters.
        role (str): "student", "lecturer" or "admin".
        student_id (str): Needed for student accounts only.

    Raises:
        AccessDenied: The person is not an administrator.
        ValueError: The details are not valid.
    """
    require(user, "admin")
    if not username:
        raise ValueError("The username is required.")
    if role not in ROLES:
        raise ValueError("The role must be student, lecturer or admin.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError("The password must have at least "
                         f"{MIN_PASSWORD_LENGTH} characters.")
    if role == "student":
        get_profile(db, user, student_id)
    else:
        student_id = None
    if db.execute("SELECT 1 FROM users WHERE username = ?",
                  (username,)).fetchone():
        raise ValueError(f"Username {username} is already taken.")
    with db:
        db.execute("INSERT INTO users "
                   "(username, password_hash, role, student_id) "
                   "VALUES (?, ?, ?, ?)",
                   (username, hash_password(password), role, student_id))


def unlock_user(db, user, username):
    """Set wrong attempts back to 0. Only administrators may do this."""
    require(user, "admin")
    with db:
        changed = db.execute("UPDATE users SET wrong_attempts = 0 "
                             "WHERE username = ?", (username,)).rowcount
    if not changed:
        raise ValueError(f"Username {username} was not found.")


def login(db, username, password):
    """
    Check the login details.

    Args:
        db (sqlite3.Connection): Open database.
        username (str): Username as typed.
        password (str): Password as typed.

    Returns:
        dict: The user's username, role and student_id.

    Raises:
        LoginError: The details are wrong or the account is locked.
    """
    user = db.execute("SELECT * FROM users WHERE username = ?",
                      (username,)).fetchone()
    if user is None:
        # Do the same slow work, so that the response time does not
        # reveal which usernames exist.
        hash_password(password)
        raise LoginError("Invalid username or password.")
    if user["wrong_attempts"] >= MAX_ATTEMPTS:
        raise LoginError("This account is locked. "
                         "Please contact an administrator.")
    if not password_matches(password, user["password_hash"]):
        with db:
            db.execute("UPDATE users SET wrong_attempts = wrong_attempts + 1 "
                       "WHERE username = ?", (username,))
        raise LoginError("Invalid username or password.")
    with db:
        db.execute("UPDATE users SET wrong_attempts = 0 WHERE username = ?",
                   (username,))
    return {"username": user["username"], "role": user["role"],
            "student_id": user["student_id"]}
