"""Admin panel tests: security, CRUD, unanswered -> FAQ, dashboard."""
import re

from app import create_app
from app.data.seeder import seed_database
from app.extensions import db
from app.models import FAQ, AdminUser, ChatLog, Deadline, Fee, Program
from conftest import ADMIN_PASS, ADMIN_USER


def test_admin_requires_login(client):
    for url in ("/admin/", "/admin/faqs/", "/admin/logs", "/admin/unanswered", "/admin/feedback"):
        resp = client.get(url)
        assert resp.status_code == 302 and "/admin/login" in resp.headers["Location"]


def test_password_is_hashed(app):
    with app.app_context():
        user = AdminUser.query.filter_by(username=ADMIN_USER).one()
        assert user.password_hash != ADMIN_PASS
        assert user.password_hash.startswith(("scrypt:", "pbkdf2:"))
        assert user.check_password(ADMIN_PASS) and not user.check_password("wrong")


def test_wrong_password_rejected(client):
    resp = client.post("/admin/login", data={"username": ADMIN_USER, "password": "nope"})
    assert resp.status_code == 200 and b"Invalid username or password" in resp.data


def test_login_lockout_after_failures(client):
    for _ in range(5):
        client.post("/admin/login", data={"username": ADMIN_USER, "password": "bad"},
                    environ_base={"REMOTE_ADDR": "10.0.0.9"})
    resp = client.post("/admin/login", data={"username": ADMIN_USER, "password": ADMIN_PASS},
                       environ_base={"REMOTE_ADDR": "10.0.0.9"})
    assert resp.status_code == 429


def test_open_redirect_blocked(client):
    resp = client.post("/admin/login?next=https://evil.example.com",
                       data={"username": ADMIN_USER, "password": ADMIN_PASS})
    assert resp.headers["Location"].endswith("/admin/")


def test_login_form_has_csrf_and_rejects_missing_token(tmp_path):
    app = create_app({"TESTING": True, "SECRET_KEY": "x",
                      "SQLALCHEMY_DATABASE_URI": "sqlite:///" + str(tmp_path / "c.db")})
    with app.app_context():
        seed_database(admin_password=ADMIN_PASS)
    client = app.test_client()
    html = client.get("/admin/login").get_data(as_text=True)
    assert 'name="csrf_token"' in html
    # Without the token, a correct password is still refused.
    resp = client.post("/admin/login", data={"username": "admin", "password": ADMIN_PASS})
    assert resp.status_code == 400          # CSRFProtect rejects before the view runs
    # With the token, login works.
    token = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', html).group(1)
    resp = client.post("/admin/login", data={"username": "admin", "password": ADMIN_PASS,
                                             "csrf_token": token})
    assert resp.status_code == 302


def test_dashboard(admin_client):
    admin_client.post("/api/chat", json={"message": "BSCS fee"})
    admin_client.post("/api/chat", json={"message": "how to make biryani"})
    html = admin_client.get("/admin/").get_data(as_text=True)
    assert "Total queries" in html and "Most asked topics" in html
    assert "Fee structure" in html and "biryani" in html


def test_all_admin_pages_load(admin_client):
    for entity in ("programs", "fees", "eligibility", "deadlines", "documents", "faqs", "settings"):
        assert admin_client.get(f"/admin/{entity}/").status_code == 200
        if entity != "settings":
            assert admin_client.get(f"/admin/{entity}/new").status_code == 200
    for url in ("/admin/logs", "/admin/logs?status=unanswered", "/admin/unanswered",
                "/admin/feedback", "/admin/password"):
        assert admin_client.get(url).status_code == 200


def test_create_edit_delete_faq_updates_chatbot(admin_client, app):
    resp = admin_client.post("/admin/faqs/new", data={
        "topic": "general", "question": "Is there a canteen on campus?",
        "alt_questions": "canteen\ncafeteria timing", "answer": "Yes, open 8 AM to 6 PM.",
        "program_id": 0, "active": "y"})
    assert resp.status_code == 302
    data = admin_client.post("/api/chat", json={"message": "is there a canteen"}).get_json()
    assert "8 AM to 6 PM" in data["reply"]

    with app.app_context():
        faq_id = FAQ.query.filter_by(question="Is there a canteen on campus?").one().id
    admin_client.post(f"/admin/faqs/{faq_id}/edit", data={
        "topic": "general", "question": "Is there a canteen on campus?",
        "alt_questions": "canteen", "answer": "Yes, open 9 AM to 5 PM.", "program_id": 0,
        "active": "y"})
    data = admin_client.post("/api/chat", json={"message": "is there a canteen"}).get_json()
    assert "9 AM to 5 PM" in data["reply"]

    admin_client.post(f"/admin/faqs/{faq_id}/delete")
    with app.app_context():
        assert db.session.get(FAQ, faq_id) is None


def test_edit_fee_and_add_deadline(admin_client, app):
    with app.app_context():
        fee = Fee.query.join(Program).filter(Program.code == "BBA").one()
        fee_id, pid = fee.id, fee.program_id
    admin_client.post(f"/admin/fees/{fee_id}/edit", data={
        "program_id": pid, "admission_fee": 0, "tuition_per_semester": 47500,
        "other_charges": 0, "notes": ""})
    reply = admin_client.post("/api/chat", json={"message": "bba fee"}).get_json()["reply"]
    assert "Rs 47,500" in reply and "Rs 0" in reply

    admin_client.post("/admin/deadlines/new", data={
        "title": "Orientation day", "date": "2027-03-05", "session": "Spring 2027",
        "description": ""})
    with app.app_context():
        assert Deadline.query.filter_by(title="Orientation day").count() == 1
    reply = admin_client.post("/api/chat", json={"message": "important dates"}).get_json()["reply"]
    assert "Orientation day" in reply


def test_duplicate_fee_record_rejected(admin_client, app):
    with app.app_context():
        pid = Program.query.filter_by(code="BSCS").one().id
    resp = admin_client.post("/admin/fees/new", data={
        "program_id": pid, "admission_fee": 1, "tuition_per_semester": 1, "other_charges": 1},
        follow_redirects=True)
    assert b"already has a record" in resp.data


def test_add_program_is_recognised(admin_client):
    admin_client.post("/admin/programs/new", data={
        "code": "bspsy", "name": "BS Psychology", "aliases": "psychology, psych",
        "department": "Psychology", "duration": "4 years (8 semesters)", "seats": 40,
        "shift": "Morning", "description": "Study of human behaviour."})
    data = admin_client.post("/api/chat", json={"message": "tell me about psychology"}).get_json()
    assert data["topic"] == "programs" and "BS Psychology" in data["reply"]


def test_convert_unanswered_to_faq(admin_client, app):
    log_id = admin_client.post("/api/chat", json={"message": "is there a swimming pool"}).get_json()["log_id"]
    assert b"swimming pool" in admin_client.get("/admin/unanswered").data
    page = admin_client.get(f"/admin/unanswered/{log_id}/convert").get_data(as_text=True)
    assert "is there a swimming pool" in page
    admin_client.post(f"/admin/unanswered/{log_id}/convert", data={
        "topic": "general", "question": "Does KUM have a swimming pool?", "alt_questions": "",
        "answer": "No, but there is a gym.", "program_id": 0, "active": "y"})
    with app.app_context():
        assert db.session.get(ChatLog, log_id).resolved is True
        faq = FAQ.query.filter_by(question="Does KUM have a swimming pool?").one()
        assert "is there a swimming pool" in faq.alt_questions
    data = admin_client.post("/api/chat", json={"message": "is there a swimming pool"}).get_json()
    assert data["answered"] and "gym" in data["reply"]


def test_dismiss_unanswered(admin_client, app):
    log_id = admin_client.post("/api/chat", json={"message": "xyzzy plugh"}).get_json()["log_id"]
    admin_client.post(f"/admin/unanswered/{log_id}/dismiss")
    with app.app_context():
        assert db.session.get(ChatLog, log_id).resolved is True


def test_edit_contact_setting(admin_client, app):
    from app.models import Setting
    with app.app_context():
        sid = Setting.query.filter_by(key="admission_phone").one().id
    admin_client.post(f"/admin/settings/{sid}/edit", data={"value": "051-0000000"})
    reply = admin_client.post("/api/chat", json={"message": "contact number"}).get_json()["reply"]
    assert "051-0000000" in reply


def test_change_password_and_logout(admin_client):
    resp = admin_client.post("/admin/password", data={
        "current_password": ADMIN_PASS, "new_password": "NewPass123", "confirm": "NewPass123"})
    assert resp.status_code == 302
    admin_client.post("/admin/logout")
    assert admin_client.get("/admin/").status_code == 302
    resp = admin_client.post("/admin/login", data={"username": ADMIN_USER, "password": "NewPass123"})
    assert resp.status_code == 302
