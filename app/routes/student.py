from flask import Blueprint, g, redirect, render_template, request, url_for
from ..db import get_connection
from ..security import login_required
student_blueprint = Blueprint("student", __name__)

@student_blueprint.route("/records")
@login_required
def records():
    grades = get_connection().execute(
        "SELECT courses.code, courses.title, grades.grade "
        "FROM grades JOIN courses ON courses.id = grades.course_id "
        "WHERE grades.user_id = ?",
        (g.user["id"],),
    ).fetchall()
    return render_template("records.html", user=g.user, grades=grades)

@student_blueprint.route("/profile", methods=["POST"])
@login_required
def update_profile():
    connection = get_connection()
    connection.execute(
        "UPDATE users SET email = ? WHERE id = ?",
        (request.form.get("email", ""), g.user["id"]),
    )
    connection.commit()
    return redirect(url_for("student.records"))
