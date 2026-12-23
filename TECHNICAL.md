# Technical Guide

## Structure

| File | Layer | Job |
|---|---|---|
| `main.py` | Interface | Login screen, menus and messages |
| `auth.py` | Logic | Accounts, password hashing and login |
| `records.py` | Logic | Profiles, grades and access rules |
| `reports.py` | Logic | Class report |
| `database.py` | Data | Tables and connection (SQLite) |

The interface calls the logic layer, and the logic layer uses the database. The logic files never print or ask for input, so the text menus could be replaced by a web page without changing them.

## Database

| Table | Main columns | Rule |
|---|---|---|
| `students` | student_id, name, programme, email | student_id is unique |
| `users` | username, password_hash, role, wrong_attempts | role is student, lecturer or admin |
| `grades` | student_id, module, mark | One mark per student and module, from 0 to 100 |

## Security decisions

- Passwords are stored only as salted PBKDF2-SHA256 hashes with 600,000 rounds.
- An unknown username takes the same work as a wrong password, so the response time does not show which usernames exist.
- Access rules are checked in the logic layer, not only in the menus.
- All SQL values are passed as parameters, which prevents SQL injection.

## Tests and continuous integration

Tests are in the `test_*.py` files, and shared set-up is in `conftest.py`. `.github/workflows/ci.yml` runs `flake8` and `pytest` on two Python versions after every push. The build fails if coverage is below 90%.

## Known limitations

- The first administrator can only be created with `demo_data.py`.
- Users cannot change their own password.
- Students and accounts cannot be deleted from the menus.
- The system was designed for one computer, not for many users at the same time.
