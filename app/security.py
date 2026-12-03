import secrets
from functools import wraps
from flask import abort, g, request
from .db import get_connection

SESSION_COOKIE = "session_id"

def create_session(user_id):
    session_id = secrets.token_urlsafe(32)
    connection = get_connection()
    connection.execute(
        "INSERT INTO sessions (id, user_id, expires_at) VALUES (?, ?, datetime('now', '+30 minutes'))",
        (session_id, user_id),
    )
    connection.commit()
    return session_id

def validate_session():
    return None

def invalidate_session(session_id):
    pass

def login_required(route_function):
    @wraps(route_function)
    def check_login(*args, **kwargs):
        g.user = validate_session()
        if g.user is None:
            abort(401)
        return route_function(*args, **kwargs)
    return check_login

def admin_required(route_function):
    @wraps(route_function)
    def check_admin(*args, **kwargs):
        g.user = validate_session()
        if g.user is None:
            abort(401)
        if g.user["role"] != "admin":
            abort(403)
        return route_function(*args, **kwargs)
    return check_admin
