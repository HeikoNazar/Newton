import os
from flask import Flask, flash, redirect, url_for
from flask_login import LoginManager
from app.models import db, User, Task, TestCase

def seed_initial_tasks():
    if Task.query.first() is not None:
        return

    tasks_data = [
        {
            "id": 1,
            "filename": "add.py",
            "title": "Add two numbers",
            "description": "Define add(a, b) that returns the sum of a and b.",
            "tests": [
                {"name": "add(2, 3)", "expected": "5"},
                {"name": "add(-1, 1)", "expected": "0"},
                {"name": "add(0, 0)", "expected": "0"},
                {"name": "add(10, -4)", "expected": "6"},
            ]
        },
    ]

    for item in tasks_data:
        task = Task(id=item["id"], filename=item["filename"], title=item["title"], description=item["description"])
        db.session.add(task)
        for t in item["tests"]:
            test_case = TestCase(task=task, name=t["name"], expected=str(t["expected"]))
            db.session.add(test_case)
    
    db.session.commit()

def create_app(test_config=None):
    app = Flask(__name__)

    os.makedirs(app.instance_path, exist_ok=True)
    db_path = os.path.join(app.instance_path, 'app.db')

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        MAX_CONTENT_LENGTH=1 * 1024 * 1024,
        MOCK_MODE=False,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{db_path}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.create_all()
        seed_initial_tasks()

    from . import auth, submissions
    app.register_blueprint(auth.bp)
    app.register_blueprint(submissions.bp)

    @app.errorhandler(413)
    def file_too_large(_error):
        flash("That file is too large. The limit is 1 MB.", "error")
        return redirect(url_for("submissions.upload_page"))

    return app
