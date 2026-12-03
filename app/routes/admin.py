from flask import Blueprint, redirect, render_template, request, url_for

from ..db import get_connection
from ..security import admin_required

admin_blueprint = Blueprint("admin", __name__, url_prefix="/admin")

@admin_blueprint.route("/")
@admin_required
def dashboard():
    connection = get_connection()
    users = connection.execute("SELECT id, username, role, email FROM users").fetchall()
    grades = connection.execute(
        "SELECT grades.id, users.username, courses.code, grades.grade "
        "FROM grades "
        "JOIN users ON users.id = grades.user_id "
        "JOIN courses ON courses.id = grades.course_id"
    ).fetchall()
    return render_template("admin.html", users=users, grades=grades)


@admin_blueprint.route("/grade/<int:grade_id>", methods=["POST"])
@admin_required
def update_grade(grade_id):
    connection = get_connection()
    connection.execute(
        "UPDATE grades SET grade = ? WHERE id = ?",
        (request.form.get("grade", ""), grade_id),
    )
    connection.commit()
    return redirect(url_for("admin.dashboard"))
