# Student Management System

A small Python system for a college. Students can see their own results, lecturers can record grades, and administrators can manage students and accounts.

**Documentation:** this page explains how to install and run the system. See the [user guide](USER_GUIDE.md) for how to use it and the [technical guide](TECHNICAL.md) for how it works.

## Requirements

- Python 3.11 or newer
- No other packages are needed to run the system

## Install and run

1. Download or clone this repository and open a terminal in its folder.
2. Create the demonstration data. This replaces any existing `college.db` file:

       python demo_data.py

3. Start the system:

       python main.py

## Demonstration accounts

| Username | Password | Role |
|---|---|---|
| admin | Demo-Admin1 | Administrator |
| lecturer | Demo-Lecturer1 | Lecturer |
| lina | Demo-Student1 | Student |

These people and passwords are invented. Do not use them for a real system.

## Run the tests

    python -m pip install -r requirements-dev.txt
    python -m pytest --cov=.

GitHub Actions also runs the tests after every push.
