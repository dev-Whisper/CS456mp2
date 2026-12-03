from flask import Blueprint, redirect, render_template, request, url_for
from ..security import SESSION_COOKIE, create_session, invalidate_session

auth_blueprint = Blueprint("auth", __name__)

@auth_blueprint.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "")
    password = request.form.get("password", "")
    return render_template("login.html", error="Login is not implemented yet."), 501

@auth_blueprint.route("/logout", methods=["POST"])
def logout():
    return redirect(url_for("public.index"))
