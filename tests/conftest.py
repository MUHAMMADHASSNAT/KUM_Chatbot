import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app                      # noqa: E402
from app.data.seeder import seed_database       # noqa: E402
from app.extensions import db                   # noqa: E402

ADMIN_USER = "admin"
ADMIN_PASS = "Test@12345"


@pytest.fixture()
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///" + str(tmp_path / "test.db"),
        "WTF_CSRF_ENABLED": False,       # most tests post forms directly
        "SECRET_KEY": "test-secret",
    })
    with app.app_context():
        seed_database(admin_username=ADMIN_USER, admin_password=ADMIN_PASS)
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def engine(app):
    with app.app_context():
        yield app.extensions["chat_engine"]


@pytest.fixture()
def admin_client(client):
    resp = client.post("/admin/login", data={"username": ADMIN_USER, "password": ADMIN_PASS})
    assert resp.status_code == 302
    return client
