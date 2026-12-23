"""NLP engine tests, including the 20 sample questions and measured accuracy."""
import pytest

from app.extensions import db
from app.models import FAQ, Fee, Program
from sample_questions import EXTRA_QUESTIONS, HELDOUT_QUESTIONS, SAMPLE_QUESTIONS


def predict(engine, question, context=None):
    r = engine.respond(question, context or {})
    return (r.topic if r.answered else "unknown"), r


def accuracy(engine, questions):
    correct = sum(predict(engine, q)[0] == expected for q, expected in questions)
    return correct / len(questions)


def test_there_are_exactly_20_sample_questions():
    assert len(SAMPLE_QUESTIONS) == 20


def test_sample_question_accuracy(engine):
    acc = accuracy(engine, SAMPLE_QUESTIONS)
    print(f"\n20 sample questions accuracy: {acc:.0%}")
    assert acc >= 0.90


def test_heldout_accuracy(engine):
    acc = accuracy(engine, HELDOUT_QUESTIONS)
    print(f"\nHeld-out accuracy: {acc:.1%}")
    assert acc >= 0.80


def test_extra_accuracy(engine):
    assert accuracy(engine, EXTRA_QUESTIONS) >= 0.80


@pytest.mark.parametrize("question,expected", SAMPLE_QUESTIONS)
def test_each_sample_question(engine, question, expected):
    got, _ = predict(engine, question)
    assert got == expected, f"{question!r}: expected {expected}, got {got}"


def test_fee_answer_comes_from_database(engine):
    _, r = predict(engine, "BSCS fee?")
    assert "BSCS" in r.reply and "Rs 52,000" in r.reply


def test_followup_uses_previous_program(engine):
    _, r1 = predict(engine, "BSCS fee?")
    _, r2 = predict(engine, "and its eligibility?", r1.context)
    assert r2.topic == "eligibility"
    assert "BSCS" in r2.reply
    # Switching program keeps the topic
    _, r3 = predict(engine, "what about BSSE?", r2.context)
    assert r3.topic == "eligibility" and "BSSE" in r3.reply
    _, r4 = predict(engine, "uski fees?", r3.context)
    assert r4.topic == "fee" and "BSSE" in r4.reply


def test_generic_question_does_not_reuse_old_program(engine):
    _, r1 = predict(engine, "BSCS fee?")
    _, r2 = predict(engine, "What is the fee structure?", r1.context)
    assert "BSSE" in r2.reply and "BBA" in r2.reply      # overview of all programs


def test_low_confidence_does_not_guess(engine):
    got, r = predict(engine, "What is the weather in Lahore today?")
    assert got == "unknown"
    assert r.answered is False
    assert "not sure" in r.reply.lower()
    assert "051-9269171" in r.reply                      # contact shown
    assert 1 <= len(r.suggestions) <= 3


def test_out_of_scope_with_program_like_word(engine):
    got, _ = predict(engine, "who won the cricket match yesterday")
    assert got == "unknown"


def test_roman_urdu(engine):
    assert predict(engine, "BSCS ki fees kitni hai?")[0] == "fee"
    assert predict(engine, "hostel ki sahulat hai?")[0] == "hostel"


def test_greeting(engine):
    got, r = predict(engine, "Assalam o Alaikum")
    assert got == "smalltalk" and "Kohsar" in r.reply


def test_admin_changes_apply_without_restart(engine, app):
    # 1) A brand-new FAQ is answered immediately.
    got, _ = predict(engine, "Is there a cricket team at the university?")
    assert got == "unknown"
    db.session.add(FAQ(topic="general", question="Does the university have a cricket team?",
                       alt_questions="cricket team\ncricket trials", answer="Yes, trials in March."))
    db.session.commit()
    got, r = predict(engine, "Is there a cricket team at the university?")
    assert got == "general" and "trials in March" in r.reply

    # 2) An edited fee shows in the next answer.
    fee = Fee.query.join(Program).filter(Program.code == "BSCS").one()
    fee.tuition_per_semester = 61000
    db.session.commit()
    assert "Rs 61,000" in predict(engine, "BSCS fee")[1].reply

    # 3) A deleted program is no longer recognised.
    db.session.delete(Program.query.filter_by(code="BSPHY").one())
    db.session.commit()
    assert "BSPHY" not in predict(engine, "Which programs are offered?")[1].reply
