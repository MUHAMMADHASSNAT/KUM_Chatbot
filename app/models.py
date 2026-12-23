"""Database tables (SQLAlchemy ORM models).

Knowledge-base tables (edited by the admin, read by the chatbot):
    Program, Fee, Eligibility, Deadline, Document, FAQ, Setting
Operational tables:
    AdminUser, ChatLog, Feedback
"""
from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db

TOPICS = [
    ("admission_process", "Admission process"),
    ("eligibility", "Eligibility"),
    ("fee", "Fee structure"),
    ("deadline", "Deadlines / dates"),
    ("documents", "Required documents"),
    ("programs", "Programs"),
    ("scholarship", "Scholarships"),
    ("hostel", "Hostel & transport"),
    ("entry_test", "Entry test"),
    ("merit", "Merit"),
    ("contact", "Contact details"),
    ("general", "General / campus"),
]
TOPIC_LABELS = dict(TOPICS)
TOPIC_LABELS.update({"smalltalk": "Greeting / small talk", "unknown": "Not understood"})


def now():
    return datetime.now()


def ur_or_en(obj, field: str, lang: str) -> str:
    """Return the Roman Urdu version of a field (e.g. criteria_ur) when lang is
    "ur" and it has been filled in; otherwise the English field."""
    if lang == "ur":
        value = (getattr(obj, field + "_ur", "") or "").strip()
        if value:
            return value
    return getattr(obj, field) or ""


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=now, nullable=False)
    updated_at = db.Column(db.DateTime, default=now, onupdate=now, nullable=False)


class Program(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)        # e.g. BSCS
    name = db.Column(db.String(120), nullable=False)                    # BS Computer Science
    aliases = db.Column(db.String(300), default="")                     # "cs, computer science"
    department = db.Column(db.String(120), default="")
    duration = db.Column(db.String(60), default="4 years (8 semesters)")
    seats = db.Column(db.Integer)
    shift = db.Column(db.String(40), default="Morning")
    description = db.Column(db.Text, default="")
    description_ur = db.Column(db.Text, default="")                     # Roman Urdu (optional)

    fee = db.relationship("Fee", back_populates="program", uselist=False,
                          cascade="all, delete-orphan")
    eligibility = db.relationship("Eligibility", back_populates="program", uselist=False,
                                  cascade="all, delete-orphan")
    faqs = db.relationship("FAQ", back_populates="program")

    def alias_list(self):
        return [a.strip() for a in (self.aliases or "").split(",") if a.strip()]

    def __repr__(self):
        return f"<Program {self.code}>"


class Fee(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    program_id = db.Column(db.Integer, db.ForeignKey("program.id"), unique=True, nullable=False)
    admission_fee = db.Column(db.Integer, default=0)          # one-time, at admission
    tuition_per_semester = db.Column(db.Integer, default=0)
    other_charges = db.Column(db.Integer, default=0)          # per semester (lab, library, exam...)
    notes = db.Column(db.String(300), default="")
    notes_ur = db.Column(db.String(300), default="")          # Roman Urdu (optional)

    program = db.relationship("Program", back_populates="fee")

    @property
    def first_semester_total(self):
        return (self.admission_fee or 0) + (self.tuition_per_semester or 0) + (self.other_charges or 0)


class Eligibility(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    program_id = db.Column(db.Integer, db.ForeignKey("program.id"), unique=True, nullable=False)
    min_percentage = db.Column(db.Integer, default=45)
    criteria = db.Column(db.Text, nullable=False)
    criteria_ur = db.Column(db.Text, default="")              # Roman Urdu (optional)
    entry_test_required = db.Column(db.Boolean, default=True)

    program = db.relationship("Program", back_populates="eligibility")


class Deadline(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    date = db.Column(db.Date, nullable=False)
    session = db.Column(db.String(40), default="")
    description = db.Column(db.String(300), default="")
    title_ur = db.Column(db.String(150), default="")          # Roman Urdu (optional)
    description_ur = db.Column(db.String(300), default="")


class Document(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(300), default="")
    required_for = db.Column(db.String(120), default="All programs")
    name_ur = db.Column(db.String(150), default="")           # Roman Urdu (optional)
    description_ur = db.Column(db.String(300), default="")
    required_for_ur = db.Column(db.String(120), default="")


class FAQ(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(40), nullable=False, default="general")
    question = db.Column(db.String(300), nullable=False)
    alt_questions = db.Column(db.Text, default="")    # other wordings, one per line
    answer = db.Column(db.Text, nullable=False)
    answer_ur = db.Column(db.Text, default="")       # optional Roman Urdu answer
    program_id = db.Column(db.Integer, db.ForeignKey("program.id"), nullable=True)
    active = db.Column(db.Boolean, default=True, nullable=False)

    program = db.relationship("Program", back_populates="faqs")

    def phrasings(self):
        alts = [q.strip() for q in (self.alt_questions or "").splitlines() if q.strip()]
        return [self.question] + alts


class Setting(TimestampMixin, db.Model):
    """Key/value settings such as contact details shown by the chatbot."""
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(60), unique=True, nullable=False)
    label = db.Column(db.String(120), default="")
    value = db.Column(db.Text, default="")


class AdminUser(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(60), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=now)

    def set_password(self, password: str):
        # werkzeug uses a salted, slow hash (scrypt/pbkdf2): the plain password is never stored.
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class ChatLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(64), index=True)
    user_message = db.Column(db.String(500), nullable=False)
    bot_response = db.Column(db.Text, nullable=False)
    topic = db.Column(db.String(40), default="unknown", index=True)
    intent_key = db.Column(db.String(60))
    programs = db.Column(db.String(120), default="")
    confidence = db.Column(db.Float, default=0.0)
    answered = db.Column(db.Boolean, default=True, index=True)
    resolved = db.Column(db.Boolean, default=False)   # admin handled an unanswered question
    created_at = db.Column(db.DateTime, default=now, index=True)

    feedback = db.relationship("Feedback", back_populates="chat_log", uselist=False,
                               cascade="all, delete-orphan")


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chat_log_id = db.Column(db.Integer, db.ForeignKey("chat_log.id"), unique=True, nullable=False)
    rating = db.Column(db.Integer, nullable=False)    # +1 thumbs up, -1 thumbs down
    created_at = db.Column(db.DateTime, default=now)

    chat_log = db.relationship("ChatLog", back_populates="feedback")
