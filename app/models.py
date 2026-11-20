from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

def utcnow():
    """Naive UTC timestamp (SQLite does not store timezones)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    submissions = db.relationship('Submission', backref='user', lazy=True)

class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(120), unique=True, nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)

    tests = db.relationship('TestCase', backref='task', lazy=True, cascade="all, delete-orphan")
    submissions = db.relationship('Submission', backref='task', lazy=True)

class TestCase(db.Model):
    __tablename__ = 'test_cases'

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    expected = db.Column(db.String(255), nullable=False)

class Submission(db.Model):
    __tablename__ = 'submissions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    submitted_at = db.Column(db.DateTime, default=utcnow())

    results = db.relationship('TestResult', backref='submission', lazy=True, cascade="all, delete-orphan")

    @property
    def task_title(self):
        return self.task.title if self.task else ""

    @property
    def passed(self):
        return sum(1 for r in self.results if r.passed)

    @property
    def total(self):
        return len(self.results)

    @property
    def all_passed(self):
        return self.total > 0 and self.passed == self.total

class TestResult(db.Model):
    __tablename__ = 'test_results'

    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False)
    test_name = db.Column(db.String(120), nullable=False)
    passed = db.Column(db.Boolean, nullable=False)
    message = db.Column(db.Text, default="")
