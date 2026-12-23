"""Chat API, feedback and page tests."""
from app import create_app
from app.extensions import db
from app.models import ChatLog, Feedback


def test_home_page_loads_with_quick_replies(client):
    html = client.get("/").get_data(as_text=True)
    assert "Kohsar University Murree" in html
    for label in ("Eligibility", "Fees", "Deadlines", "Documents", "Programs"):
        assert label in html
    assert "vendor/bootstrap/bootstrap.min.css" in html     # Bootstrap served locally
    assert "SAMPLE DATA" in html


def test_static_bootstrap_is_local(client):
    assert client.get("/static/vendor/bootstrap/bootstrap.min.css").status_code == 200
    assert client.get("/static/vendor/bootstrap/bootstrap.bundle.min.js").status_code == 200


def test_chat_api_answers_and_logs(client, app):
    resp = client.post("/api/chat", json={"message": "BSCS ki fees kitni hai?"})
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["topic"] == "fee" and data["answered"] is True
    assert "time" in data and data["log_id"]
    with app.app_context():
        log = db.session.get(ChatLog, data["log_id"])
        assert log.programs == "BSCS"


def test_chat_api_followup_in_same_session(client):
    client.post("/api/chat", json={"message": "BSCS fee?"})
    data = client.post("/api/chat", json={"message": "and its eligibility?"}).get_json()
    assert data["topic"] == "eligibility" and "BSCS" in data["reply"]


def test_chat_api_rejects_empty(client):
    assert client.post("/api/chat", json={"message": "   "}).status_code == 400


def test_unanswered_is_logged(client, app):
    data = client.post("/api/chat", json={"message": "how to make biryani"}).get_json()
    assert data["answered"] is False and data["suggestions"]
    with app.app_context():
        assert ChatLog.query.filter_by(answered=False).count() == 1


def test_feedback(client, app):
    log_id = client.post("/api/chat", json={"message": "hostel"}).get_json()["log_id"]
    assert client.post("/api/feedback", json={"log_id": log_id, "rating": 1}).status_code == 200
    # Changing the vote updates the same row.
    assert client.post("/api/feedback", json={"log_id": log_id, "rating": -1}).status_code == 200
    with app.app_context():
        assert Feedback.query.count() == 1
        assert Feedback.query.first().rating == -1
    assert client.post("/api/feedback", json={"log_id": log_id, "rating": 5}).status_code == 400


def test_feedback_only_for_own_session(client, app):
    log_id = client.post("/api/chat", json={"message": "hostel"}).get_json()["log_id"]
    other = app.test_client()
    other.get("/")
    assert other.post("/api/feedback", json={"log_id": log_id, "rating": 1}).status_code == 404


def test_csrf_blocks_api_without_token(tmp_path):
    app = create_app({"TESTING": True, "SECRET_KEY": "x",
                      "SQLALCHEMY_DATABASE_URI": "sqlite:///" + str(tmp_path / "c.db")})
    resp = app.test_client().post("/api/chat", json={"message": "hi"})
    assert resp.status_code == 400          # CSRF token missing


def test_security_headers(client):
    resp = client.get("/")
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]
