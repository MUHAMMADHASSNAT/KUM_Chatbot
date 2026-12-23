"""Student-facing routes: the chat page and its JSON API."""
from uuid import uuid4

from flask import Blueprint, current_app, jsonify, render_template, request, session

from ..extensions import db
from ..models import ChatLog, Feedback, Program

chat_bp = Blueprint("chat", __name__)

QUICK_REPLIES = [
    ("Eligibility", "What is the eligibility criteria?"),
    ("Fees", "What is the fee structure?"),
    ("Deadlines", "What are the admission deadlines?"),
    ("Documents", "Which documents are required?"),
    ("Programs", "Which programs are offered?"),
]


def _session_id():
    if "sid" not in session:
        session["sid"] = uuid4().hex
    return session["sid"]


@chat_bp.route("/")
def index():
    _session_id()
    return render_template("index.html", quick_replies=QUICK_REPLIES)


@chat_bp.post("/api/chat")
def api_chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify(error="Please type a question."), 400
    message = message[: current_app.config["MAX_MESSAGE_LENGTH"]]

    engine = current_app.extensions["chat_engine"]
    result = engine.respond(message, session.get("ctx"))
    session["ctx"] = result.context

    codes = []
    for pid in result.program_ids:
        p = db.session.get(Program, pid)
        if p:
            codes.append(p.code)

    log = ChatLog(session_id=_session_id(), user_message=message, bot_response=result.reply,
                  topic=result.topic, intent_key=result.intent_key, programs=",".join(codes),
                  confidence=round(result.confidence, 4), answered=result.answered)
    db.session.add(log)
    db.session.commit()

    return jsonify(reply=result.reply, topic=result.topic,
                   confidence=round(result.confidence, 3), answered=result.answered,
                   suggestions=result.suggestions, log_id=log.id, lang=result.lang,
                   time=log.created_at.strftime("%I:%M %p").lstrip("0"))


@chat_bp.post("/api/feedback")
def api_feedback():
    data = request.get_json(silent=True) or {}
    try:
        log_id = int(data.get("log_id"))
        rating = int(data.get("rating"))
    except (TypeError, ValueError):
        return jsonify(error="Invalid feedback."), 400
    if rating not in (1, -1):
        return jsonify(error="Rating must be 1 or -1."), 400

    log = db.session.get(ChatLog, log_id)
    # Students can only rate answers from their own chat session.
    if log is None or log.session_id != session.get("sid"):
        return jsonify(error="Message not found."), 404

    fb = log.feedback or Feedback(chat_log_id=log.id, rating=rating)
    fb.rating = rating
    db.session.add(fb)
    db.session.commit()
    return jsonify(ok=True, rating=rating)


@chat_bp.post("/api/reset")
def api_reset():
    session.pop("ctx", None)
    return jsonify(ok=True)
