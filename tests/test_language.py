"""Greetings / small talk and replying in the student's language (English or Roman Urdu)."""
import pytest

from app.nlp import preprocess as pp


def ask(engine, message, context=None):
    return engine.respond(message, context or {})


@pytest.mark.parametrize("msg", ["hello", "Hi", "hey!", "Hello sir", "hi there", "good morning"])
def test_english_greeting_reply(engine, msg):
    r = ask(engine, msg)
    assert r.topic == "smalltalk" and r.lang == "en"
    assert r.reply.startswith("Hello!")
    assert "How can I help you?" in r.reply
    assert "admission chatbot of Kohsar University Murree" in r.reply


@pytest.mark.parametrize("msg", ["salam", "Assalam o Alaikum", "AOA", "assalamualaikum ji"])
def test_salam_gets_roman_urdu_reply(engine, msg):
    r = ask(engine, msg)
    assert r.topic == "smalltalk" and r.lang == "ur"
    assert r.reply.startswith("Wa Alaikum Assalam!")
    assert "Kohsar University Murree ka admission chatbot" in r.reply
    assert "kya madad" in r.reply


@pytest.mark.parametrize("msg,lang", [("how are you?", "en"), ("kaise ho", "ur"),
                                      ("kya haal hai", "ur"), ("aap kaise hain?", "ur")])
def test_how_are_you(engine, msg, lang):
    r = ask(engine, msg)
    assert r.intent_key == "talk:how_are_you" and r.lang == lang


@pytest.mark.parametrize("msg,topic_key", [("shukriya", "talk:thanks"), ("thank you", "talk:thanks"),
                                           ("allah hafiz", "talk:goodbye"), ("ok", "talk:ack"),
                                           ("theek hai", "talk:ack"), ("tum kaun ho", "talk:bot_identity")])
def test_other_smalltalk(engine, msg, topic_key):
    assert ask(engine, msg).intent_key == topic_key


def test_greeting_plus_question_answers_the_question(engine):
    r = ask(engine, "Hello, BSCS fee?")
    assert r.topic == "fee" and r.reply.startswith("Hello! ") and "Rs 52,000" in r.reply
    r = ask(engine, "Assalam o alaikum, BSCS ki fees kitni hai?")
    assert r.topic == "fee" and r.reply.startswith("Wa Alaikum Assalam! ")


def test_roman_urdu_structured_answer(engine):
    r = ask(engine, "BSCS ki fees kitni hai?")
    assert r.lang == "ur" and "ki fee ki tafseel" in r.reply and "Rs 52,000" in r.reply
    r = ask(engine, "BSCS fee?")
    assert r.lang == "en" and "Fee structure for BSCS" in r.reply


def test_roman_urdu_faq_answer(engine):
    r = ask(engine, "hostel ki sahulat hai?")
    assert r.topic == "hostel" and r.lang == "ur" and "hostel seats hain" in r.reply
    r = ask(engine, "Is a hostel available?")
    assert r.lang == "en" and "limited hostel seats" in r.reply


def test_roman_urdu_fallback(engine):
    r = ask(engine, "mujhe biryani ki recipe batao")
    assert r.answered is False and r.lang == "ur"
    assert "Maaf kijiye" in r.reply and "051-9269171" in r.reply


def test_roman_urdu_followup(engine):
    r1 = ask(engine, "BSSE ki eligibility kya hai?")
    r2 = ask(engine, "aur uski fees?", r1.context)
    assert r2.topic == "fee" and "BSSE" in r2.reply and r2.lang == "ur"


def test_language_detection():
    assert pp.is_roman_urdu("BSCS ki fees kitni hai?")
    assert pp.is_roman_urdu("kaise ho")
    assert not pp.is_roman_urdu("What is the fee of BSCS?")
    assert not pp.is_roman_urdu("hello")


def test_strip_greeting():
    assert pp.strip_greeting("Hello, BSCS fee?") == "BSCS fee?"
    assert pp.strip_greeting("Assalam o alaikum sir hostel?") == "hostel?"
    assert pp.strip_greeting("BSCS fee?") == "BSCS fee?"
    assert pp.strip_greeting("good fee structure") == "good fee structure"


def test_api_returns_language(client):
    data = client.post("/api/chat", json={"message": "salam"}).get_json()
    assert data["lang"] == "ur" and data["reply"].startswith("Wa Alaikum Assalam")


def test_admin_can_edit_roman_urdu_answer(admin_client, app):
    from app.models import FAQ
    with app.app_context():
        faq = FAQ.query.filter_by(question="Is there a separate hostel for girls?").one()
        fid, alts = faq.id, faq.alt_questions
    admin_client.post(f"/admin/faqs/{fid}/edit", data={
        "topic": "hostel", "question": "Is there a separate hostel for girls?", "alt_questions": alts,
        "answer": "Yes, a girls hostel is available.", "answer_ur": "Ji haan, girls hostel mojood hai.",
        "program_id": 0, "active": "y"})
    assert "girls hostel mojood hai" in admin_client.post(
        "/api/chat", json={"message": "larkiyon ke liye hostel hai?"}).get_json()["reply"]
    assert "girls hostel is available" in admin_client.post(
        "/api/chat", json={"message": "Is there a girls hostel?"}).get_json()["reply"]


def test_old_database_is_upgraded(tmp_path):
    """A database made before answer_ur existed gets the column automatically."""
    import sqlite3

    from app import create_app
    path = tmp_path / "old.db"
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE faq (id INTEGER PRIMARY KEY, topic VARCHAR(40), question VARCHAR(300), "
                "alt_questions TEXT, answer TEXT, program_id INTEGER, active BOOLEAN, "
                "created_at DATETIME, updated_at DATETIME)")
    con.execute("INSERT INTO faq (topic, question, alt_questions, answer, active, created_at, updated_at) "
                "VALUES ('hostel', 'Is there a separate hostel for girls?', '', 'Yes.', 1, "
                "'2026-01-01', '2026-01-01')")
    con.commit()
    con.close()
    app = create_app({"TESTING": True, "SECRET_KEY": "x", "SQLALCHEMY_DATABASE_URI": f"sqlite:///{path}"})
    with app.app_context():
        from app.models import FAQ
        assert "Larkiyon" in FAQ.query.one().answer_ur


# ---------------- eligibility, documents, dates, programs in Roman Urdu

def test_roman_urdu_eligibility_is_fully_roman_urdu(engine):
    r = ask(engine, "BSCS ki eligibility kya hai?")
    assert r.topic == "eligibility" and r.lang == "ur"
    assert "kam az kam 50% marks" in r.reply and "deficiency courses pass karne honge" in r.reply
    assert "with at least" not in r.reply            # no English criteria text
    assert "Entry test zaroori hai: Haan" in r.reply


def test_english_eligibility_stays_english(engine):
    r = ask(engine, "What is the eligibility for BSCS?")
    assert r.lang == "en" and "with at least 50% marks" in r.reply and "kam az kam" not in r.reply


def test_roman_urdu_documents(engine):
    r = ask(engine, "admission ke liye konse documents chahiye?")
    assert r.topic == "documents" and r.lang == "ur"
    assert "Umeedwar ka CNIC ya B-Form" in r.reply and "Passport size tasaveer" in r.reply
    assert "[Doosre boards]" in r.reply
    assert "photocopies" in r.reply and "Two attested" not in r.reply


def test_english_documents_stay_english(engine):
    r = ask(engine, "Which documents are required?")
    assert r.lang == "en" and "CNIC or B-Form of the applicant" in r.reply


def test_roman_urdu_deadlines(engine):
    r = ask(engine, "admission ki akhri tareekh kab hai?")
    assert r.topic == "deadline" and r.lang == "ur"
    assert "Application jama karwane ki akhri tareekh" in r.reply and "Pehli merit list" in r.reply


def test_roman_urdu_program_overview(engine):
    r = ask(engine, "BSCS ke baare mein batain")
    assert r.topic == "programs" and r.lang == "ur"
    assert "4 saal ki degree" in r.reply and "Muddat: 4 saal (8 semesters)" in r.reply
    assert "Subah aur Shaam" in r.reply


def test_roman_urdu_fee_note(engine):
    r = ask(engine, "BBA ki fees kitni hai?")
    assert "KUM accounts office se tasdeeq karein" in r.reply


def test_missing_roman_urdu_falls_back_to_english(engine, app):
    from app.extensions import db
    from app.models import Eligibility, Program
    e = Eligibility.query.join(Program).filter(Program.code == "BBA").one()
    e.criteria_ur = ""
    db.session.commit()
    r = ask(engine, "BBA ki eligibility kya hai?")
    assert r.lang == "ur" and "Intermediate in any group" in r.reply   # English text, Roman Urdu labels
    assert "Kam az kam marks" in r.reply


def test_admin_edits_roman_urdu_eligibility_and_document(admin_client, app):
    from app.models import Document, Eligibility, Program
    with app.app_context():
        e = Eligibility.query.join(Program).filter(Program.code == "BSIT").one()
        eid, pid = e.id, e.program_id
        d = Document.query.filter_by(name="Domicile certificate").one()
        did = d.id
    admin_client.post(f"/admin/eligibility/{eid}/edit", data={
        "program_id": pid, "min_percentage": 45, "criteria": "ICS with 45% marks.",
        "criteria_ur": "ICS mein 45% marks zaroori hain.", "entry_test_required": "y"})
    admin_client.post(f"/admin/documents/{did}/edit", data={
        "name": "Domicile certificate", "description": "One attested photocopy",
        "required_for": "All programs", "name_ur": "Domicile ki sanad",
        "description_ur": "Aik attested copy", "required_for_ur": ""})
    reply = admin_client.post("/api/chat", json={"message": "BSIT ki eligibility kya hai?"}).get_json()["reply"]
    assert "ICS mein 45% marks zaroori hain." in reply
    reply = admin_client.post("/api/chat", json={"message": "kagzat kya chahiye"}).get_json()["reply"]
    assert "Domicile ki sanad: Aik attested copy" in reply
    reply = admin_client.post("/api/chat", json={"message": "BSIT eligibility?"}).get_json()["reply"]
    assert "ICS with 45% marks." in reply


def test_old_database_gets_all_roman_urdu_columns(tmp_path):
    import sqlite3

    from app import create_app
    path = tmp_path / "old2.db"
    con = sqlite3.connect(path)
    con.executescript("""
        CREATE TABLE program (id INTEGER PRIMARY KEY, code VARCHAR(20) UNIQUE NOT NULL, name VARCHAR(120),
            aliases VARCHAR(300), department VARCHAR(120), duration VARCHAR(60), seats INTEGER,
            shift VARCHAR(40), description TEXT, created_at DATETIME, updated_at DATETIME);
        CREATE TABLE eligibility (id INTEGER PRIMARY KEY, program_id INTEGER UNIQUE, min_percentage INTEGER,
            criteria TEXT, entry_test_required BOOLEAN, created_at DATETIME, updated_at DATETIME);
        CREATE TABLE document (id INTEGER PRIMARY KEY, name VARCHAR(150), description VARCHAR(300),
            required_for VARCHAR(120), created_at DATETIME, updated_at DATETIME);
        INSERT INTO program VALUES (1,'BSCS','BS Computer Science','','','4 years (8 semesters)',60,
            'Morning','A degree.','2026-01-01','2026-01-01');
        INSERT INTO eligibility VALUES (1,1,50,'50% marks.',1,'2026-01-01','2026-01-01');
        INSERT INTO document VALUES (1,'Domicile certificate','One attested photocopy','All programs',
            '2026-01-01','2026-01-01');
    """)
    con.commit()
    con.close()
    app = create_app({"TESTING": True, "SECRET_KEY": "x", "SQLALCHEMY_DATABASE_URI": f"sqlite:///{path}"})
    with app.app_context():
        from app.models import Document, Eligibility, Program
        assert "4 saal ki degree" in Program.query.one().description_ur
        assert "kam az kam 50%" in Eligibility.query.one().criteria_ur
        assert Document.query.one().description_ur == "Aik attested photocopy"
