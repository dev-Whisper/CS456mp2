import os
import secrets
from flask import Flask


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", secrets.token_hex(32))
    app.config["DATABASE"] = os.path.join(app.instance_path, "portal.db")

    from . import db
    db.init_app(app)
    db.init_db_if_missing(app)

    from .routes import admin, auth, public, student
    app.register_blueprint(public.public_blueprint)
    app.register_blueprint(auth.auth_blueprint)
    app.register_blueprint(student.student_blueprint)
    app.register_blueprint(admin.admin_blueprint)

    return app
