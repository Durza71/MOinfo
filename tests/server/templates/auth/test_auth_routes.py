import pytest
from flask import Flask
from unittest.mock import patch

from server.templates.auth.routes import auth_bp
from config.errors import Errors

@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test-secret"
    app.register_blueprint(auth_bp)

    @app.route("/")
    def index():
        return "INDEX"

    return app


@pytest.fixture
def client(app):
    return app.test_client()

@patch("server.templates.auth.routes.render_template")
def test_login_get(mock_render, client):
    mock_render.return_value = "LOGIN_PAGE"

    response = client.get("/login")

    assert response.status_code == 200
    assert response.data == b"LOGIN_PAGE"

@patch("server.templates.auth.routes.verify_user")
def test_login_post_success(mock_verify, client):
    mock_verify.return_value = True

    response = client.post("/login", data={
        "username": "testuser",
        "password": "password"
    })

    assert response.status_code == 302
    assert response.location.endswith("/")

@patch("server.templates.auth.routes.verify_user")
def test_login_post_invalid(mock_verify, client):
    mock_verify.return_value = False

    response = client.post("/login", data={
        "username": "baduser",
        "password": "badpass"
    })

    assert response.status_code == 200
    assert b"Invalid username or password" in response.data

@patch("server.templates.auth.routes.render_template")
def test_register_get(mock_render, client):
    mock_render.return_value = "REGISTER_PAGE"

    response = client.get("/register")

    assert response.status_code == 200
    assert response.data == b"REGISTER_PAGE"

@patch("server.templates.auth.routes.create_user")
def test_register_success(mock_create, client):
    response = client.post("/register", data={
        "username": "newuser",
        "password": "pass",
        "email": "test@example.com",
        "phone": "1234567890"
    })

    assert response.status_code == 302
    assert response.location.endswith("/")

@patch("server.templates.auth.routes.create_user")
def test_register_duplicate_username(mock_create, client):
    mock_create.side_effect = Errors.DUPLICATE_USER_NAME_ERROR

    response = client.post("/register", data={
        "username": "existing",
        "password": "pass",
        "email": "test@example.com",
        "phone": "123"
    })

    assert b"Username already exists" in response.data

@patch("server.templates.auth.routes.create_user")
def test_register_duplicate_email(mock_create, client):
    mock_create.side_effect = Errors.DUPLICATE_EMAIL_ERROR

    response = client.post("/register", data={
        "username": "user",
        "password": "pass",
        "email": "dup@example.com",
        "phone": "123"
    })

    assert b"Another user registered with that email" in response.data

@patch("server.templates.auth.routes.create_user")
def test_register_duplicate_phone(mock_create, client):
    mock_create.side_effect = Errors.DUPLICATE_PHONE_ERROR

    response = client.post("/register", data={
        "username": "user",
        "password": "pass",
        "email": "test@example.com",
        "phone": "999"
    })

    assert b"Another user registered with that phone number" in response.data

def test_logout_clears_session(client):
    with client.session_transaction() as sess:
        sess["username"] = "testuser"

    response = client.get("/logout")

    assert response.status_code == 302
    assert response.location.endswith("/")

def test_return_from_last_on(client):
    with client.session_transaction() as sess:
        sess["last_on"] = "/dashboard"

    response = client.get("/logout")

    assert response.location.endswith("/dashboard")
