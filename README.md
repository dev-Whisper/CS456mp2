CS456 Mini Project 2, Part 1: a small Flask + SQLite course portal with

Team: Ali Davachi, Ryan Kispert, Jaxson Oles, Lanna Bradshaw

# Run Command

Requires Python 3.9+. From the repository folder:
python run.py
(On macOS/Linux use `python3 run.py` if `python` is not Python 3.)

http://localhost:8000

To reset the database, stop the server and delete `instance/portal.db`.

# Seeded accounts

| Username | Password    | Role    |
|----------|-------------|---------|
| user1    | user1pass   | student |
| user2    | user2pass   | student |
| admin    | adminpass   | admin   |

# Pages

| URL                       | Who                 | What                                      |
|---------------------------|---------------------|-------------------------------------------|
| `/`                       | anyone              | Home page                                 |
| `/login` (GET/POST)       | anyone              | Log in                                    |
| `/logout` (POST)          | logged in           | Log out                                   |
| `/records`                | student             | View own grades (protected op 1)      |
| `/profile` (POST)         | student             | Update own email (protected op 2)     |
| `/admin/`                 | admin               | View all users and grades                 |
| `/admin/grade/<id>` (POST)| admin               | Change any grade (protected op 2)         |

# Project layout

```
run.py              one-command launcher (creates .venv, installs, runs)
requirements.txt
app/
  __init__.py       app factory
  db.py             SQLite schema + seed data
  security.py       session store + login_required / admin_required
  routes/           public.py, auth.py, student.py, admin.py
  templates/        plain HTML pages
```
