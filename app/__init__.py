import os
from flask import Flask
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
        {
            "id": 2,
            "filename": "subtract.py",
            "title": "Subtract two numbers",
            "description": "Define subtract(a, b) that returns a minus b.",
            "tests": [
                {"name": "subtract(5, 2)", "expected": "3"},
                {"name": "subtract(0, 5)", "expected": "-5"},
            ]
        },
        {
            "id": 3,
            "filename": "is_even.py",
            "title": "Check if number is even",
            "description": "Define is_even(n) that returns True if n is even, False otherwise.",
            "tests": [
                {"name": "is_even(4)", "expected": "True"},
                {"name": "is_even(7)", "expected": "False"},
            ]
        },
        {
            "id": 4,
            "filename": "reverse_string.py",
            "title": "Reverse a string",
            "description": "Define reverse_string(s) that returns s reversed.",
            "tests": [
                {"name": "reverse_string('hello')", "expected": "'olleh'"},
            ]
        },
        {
            "id": 5,
            "filename": "factorial.py",
            "title": "Calculate factorial",
            "description": "Define factorial(n) that returns n!.",
            "tests": [
                {"name": "factorial(5)", "expected": "120"},
            ]
        },
    ]

    for item in tasks_data:
        task = Task(
                id=item["id"],
                filename = item["filename"], 
                title=item["title"], 
                description=item["description"])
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
        SECRET_KEY=os.environ.get('SECRET_KEY', 'dev-key-for-testing'),
        SQLALCHEMY_DATABASE_URI=f'sqlite:///{db_path}',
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
        return db.session.get(User, int(user_id))

    from app.auth import bp as auth_bp
    from app.submissions import bp as submissions_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(submissions_bp)

    with app.app_context():
        db.create_all()
        seed_initial_tasks()

    return app
