import pytest
from app import create_app, db
from app.models import Task, User

@pytest.fixture
def app():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SECRET_KEY': 'test-secret'
    })
    with app.app_context():
        db.create_all()
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

def test_database_initialization(app):
    with app.app_context():
        # Verify 5 default tasks were seeded into SQLite
        tasks = Task.query.all()
        assert len(tasks) == 5

def test_user_creation(app):
    with app.app_context():
        user = User(username="testuser", password_hash="hashed_pw")
        db.session.add(user)
        db.session.commit()
        
        saved_user = User.query.filter_by(username="testuser").first()
        assert saved_user is not None
        assert saved_user.username == "testuser"
