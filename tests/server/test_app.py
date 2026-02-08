import pytest
from unittest.mock import patch

from flask import Flask

# Import your factory
from server.app import create_app

def test_create_app_returns_flask_app():
    app = create_app()
    assert isinstance(app, Flask)

def test_app_config_values():
    app = create_app()

    assert app.config["SQLALCHEMY_DATABASE_URI"] is not None
    assert app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] is False
    assert app.secret_key == "CHANGE_THIS_SECRET_KEY"

@patch("server.app.db.init_app")
def test_db_initialized(mock_init_app):
    app = create_app()

    mock_init_app.assert_called_once_with(app)

def test_blueprints_registered():
    app = create_app()

    registered = app.blueprints.keys()

    assert "auth" in registered
    assert "pref" in registered
    assert "admin" in registered
    assert "bills" in registered

def test_index_route(client):
    response = client.get("/")
    assert response.status_code == 200

@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client
