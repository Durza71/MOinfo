import pytest
from unittest.mock import MagicMock, patch

from flask import Flask

from server.templates.admin.routes import admin_bp

@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test-secret"
    app.register_blueprint(admin_bp)
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    return app.test_client()

@patch("server.templates.admin.routes.render_template")
@patch("server.templates.admin.routes.db")
def test_display_users(mock_db, mock_render, client):
    # Mock DB query chain
    mock_user = MagicMock()
    mock_db.session.query.return_value.options.return_value.all.return_value = [mock_user]

    mock_render.return_value = "OK"

    response = client.get("/admin/users")

    assert response.status_code == 200

    mock_db.session.query.assert_called_once()
    mock_render.assert_called_once_with(
        "admin/users.html",
        users=[mock_user]
    )

@patch("server.templates.admin.routes.render_template")
@patch("server.templates.admin.routes.joinedload")
@patch("server.templates.admin.routes.Bill")
def test_display_bills(mock_bill, mock_joinedload, mock_render, client):
    # Prevent SQLAlchemy from evaluating joinedload()
    mock_joinedload.return_value = None

    # Mock query chain
    mock_bill.query.options.return_value.all.return_value = ["bill1", "bill2"]

    mock_render.return_value = "OK"

    response = client.get("/admin/bills")

    assert response.status_code == 200

    mock_render.assert_called_once_with(
        "admin/bills.html",
        bills=["bill1", "bill2"]
    )


@patch("server.templates.admin.routes.render_template")
@patch("server.templates.admin.routes.get_all_policy_areas")
@patch("server.templates.admin.routes.db")
def test_display_policy_areas(mock_db, mock_get_areas, mock_render, client):
    mock_get_areas.return_value = ["Health", "Economy"]
    mock_render.return_value = "OK"

    response = client.get("/admin/policy_areas")

    assert response.status_code == 200

    mock_get_areas.assert_called_once_with(mock_db.session)
    mock_render.assert_called_once_with(
        "admin/policy_areas.html",
        areas=["Health", "Economy"]
    )
