import os
import sqlite3
from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA = """
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('student', 'admin')),
    email         TEXT
);

CREATE TABLE sessions (
    id         TEXT PRIMARY KEY,          -- the session identifier sent in the cookie
    user_id    INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TEXT
);

CREATE TABLE courses (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    code  TEXT NOT NULL,
    title TEXT NOT NULL
);

CREATE TABLE grades (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL REFERENCES users(id),
    course_id INTEGER NOT NULL REFERENCES courses(id),
    grade     TEXT NOT NULL
);
"""

USERS = [
    ("user1", "user1pass", "student", "mreyes@portal.test"),
    ("user2", "user2pass", "student", "tnguyen@portal.test"),
    ("admin", "adminpass", "admin", "registrar@portal.test"),
]

COURSES = [
    ("CS456", "Modern Cybersecurity"),
    ("CS362", "Software Engineering II"),
    ("CS325", "Analysis of Algorithms"),
    ("ECE271", "Digital Logic Design"),
]

GRADES = [
    ("user1", "CS456", "A-"),
    ("user1", "CS362", "B"),
    ("user1", "ECE271", "C+"),
    ("user2", "CS456", "B+"),
    ("user2", "CS325", "A"),
]

def get_connection():
    if "connection" not in g:
        g.connection = sqlite3.connect(current_app.config["DATABASE"])
        g.connection.row_factory = sqlite3.Row
        g.connection.execute("PRAGMA foreign_keys = ON")
    return g.connection

def close_connection(error=None):
    connection = g.pop("connection", None)
    if connection is not None:
        connection.close()

def init_app(app):
    app.teardown_appcontext(close_connection)

def init_db_if_missing(app):
    if os.path.exists(app.config["DATABASE"]):
        return
    with app.app_context():
        connection = get_connection()
        connection.executescript(SCHEMA)
        for username, password, role, email in USERS:
            connection.execute(
                "INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                (username, generate_password_hash(password), role, email),
            )
        for course_code, course_title in COURSES:
            connection.execute("INSERT INTO courses (code, title) VALUES (?, ?)", (course_code, course_title))
        for username, course_code, grade in GRADES:
            connection.execute(
                "INSERT INTO grades (user_id, course_id, grade) VALUES ("
                "(SELECT id FROM users WHERE username = ?),"
                "(SELECT id FROM courses WHERE code = ?), ?)",
                (username, course_code, grade),
            )
        connection.commit()
        print("Database created and seeded at", app.config["DATABASE"])
