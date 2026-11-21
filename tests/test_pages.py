import io

import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SECRET_KEY": "test"})
    return app.test_client()


def login(client):
    return client.post("/login", data={"username": "nazar", "password": "x"})

def test_pages_require_login(client):
    for path in ["/", "/tasks", "/submissions/1"]:
        response = client.get(path)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

def test_login_page_renders(client):
    assert client.get("/login").status_code == 200

def test_login_rejects_empty_fields(client):
    response = client.post("/login", data={"username": "", "password": ""})
    assert response.status_code == 400

def test_main_and_tasks_pages_render(client):
    login(client)
    assert client.get("/").status_code == 200
    assert b"Add two numbers" in client.get("/tasks").data

def test_upload_python_file_redirects_to_results(client):
    login(client)
    code = b"def add(a, b):\n    return a + b\n"
    data = {"task_id": "1", "file": (io.BytesIO(code), "add.py")}
    response = client.post("/upload", data=data, content_type="multipart/form-data")
    assert response.status_code == 302
    page = client.get(response.headers["Location"])
    assert page.status_code == 200
    assert b"All 4 tests passed" in page.data

def test_upload_rejects_non_python_file(client):
    login(client)
    data = {"task_id": "1", "file": (io.BytesIO(b"hello"), "notes.txt")}
    response = client.post(
        "/upload", data=data, content_type="multipart/form-data", follow_redirects=True
    )
    assert b"Only .py files are accepted." in response.data


def test_unknown_submission_is_404(client):
    login(client)
    assert client.get("/submissions/9999").status_code == 404

#ensures main page needs login
def test_main_page_requires_login(client):
    response = client.get("/")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

#ensures tasks page needs a login
def test_tasks_page_requires_login(client):
    response = client.get("/tasks")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

#invalid file upload
def test_upload_rejects_non_python_file(client):
    response = client.post(
        "/upload",
        data={
            "file": (
                b"this is not a python file",
                "test.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
#ensures login on task page
def test_tasks_page_requires_login(client):
    response = client.get("/tasks")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
#ensures login on main page
def test_main_page_requires_login(client):
    response = client.get("/")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
