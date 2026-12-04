from flask import Blueprint, redirect, render_template, request, url_for
from werkzeug.security import check_password_hash

from ..db import get_connection
from ..security import SESSION_COOKIE, create_session, invalidate_session

auth_blueprint = Blueprint("auth", __name__)

@auth_blueprint.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "")
    password = request.form.get("password", "")

    #find the user in db
    user = get_connection().execute(
        "SELECT id, role, password_hash FROM users WHERE username = ?", (username,)
    ).fetchone()

    #wrong username or password: 401. SR-01
    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template("login.html", error="Invalid username or password"), 401

    #create session for correct login. SR-02
    session_id = create_session(user["id"])

    #sends user to correct page based on role
    if user["role"] == "admin":
        response = redirect(url_for("admin.dashboard"))
    else:
        response = redirect(url_for("student.records"))

    #save session id in the browser
    response.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="Lax")
    return response

@auth_blueprint.route("/logout", methods=["POST"])
def logout():
    #delete session and clear cookie. SR-04
    invalidate_session(request.cookies.get(SESSION_COOKIE))
    response = redirect(url_for("public.index"))
    response.delete_cookie(SESSION_COOKIE)
    return response
