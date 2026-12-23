"""Application factory: builds and configures the Flask app."""
import os

import click
from flask import Flask

from .config import Config
from .extensions import csrf, db, login_manager


# Roman Urdu columns added after the first version: (table, column, SQL type).
_UR_COLUMNS = [
    ("faq", "answer_ur", "TEXT"),
    ("program", "description_ur", "TEXT"),
    ("fee", "notes_ur", "VARCHAR(300)"),
    ("eligibility", "criteria_ur", "TEXT"),
    ("deadline", "title_ur", "VARCHAR(150)"),
    ("deadline", "description_ur", "VARCHAR(300)"),
    ("document", "name_ur", "VARCHAR(150)"),
    ("document", "description_ur", "VARCHAR(300)"),
    ("document", "required_for_ur", "VARCHAR(120)"),
]


def _upgrade_database():
    """Small automatic migration for databases created by older versions:
    adds any missing Roman Urdu column and fills it for the sample data
    (only where it is still empty, so admin edits are never overwritten)."""
    from sqlalchemy import inspect, text

    from .data import sample_answers_ur as ur
    from .models import FAQ, Deadline, Document, Fee, Program

    inspector = inspect(db.engine)
    existing = {}
    missing = []
    for table, column, sql_type in _UR_COLUMNS:
        if table not in existing:
            existing[table] = ({c["name"] for c in inspector.get_columns(table)}
                               if inspector.has_table(table) else None)
        if existing[table] is not None and column not in existing[table]:
            missing.append((table, column, sql_type))
    if not missing:
        return
    with db.engine.begin() as conn:
        for table, column, sql_type in missing:
            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {sql_type} DEFAULT ''"))

    def fill(obj, field, value):
        if value and not (getattr(obj, field) or "").strip():
            setattr(obj, field, value)

    for faq in FAQ.query.all():
        fill(faq, "answer_ur", ur.FAQ_ANSWERS_UR.get(faq.question))
    for p in Program.query.all():
        desc_ur, criteria_ur = ur.PROGRAMS_UR.get(p.code, ("", ""))
        fill(p, "description_ur", desc_ur)
        if p.eligibility:
            fill(p.eligibility, "criteria_ur", criteria_ur)
    for f in Fee.query.all():
        if f.notes and f.notes.startswith("Sample figures"):
            fill(f, "notes_ur", ur.FEE_NOTE_UR)
    for d in Deadline.query.all():
        title_ur, desc_ur = ur.DEADLINES_UR.get(d.title, ("", ""))
        fill(d, "title_ur", title_ur)
        fill(d, "description_ur", desc_ur)
    for d in Document.query.all():
        name_ur, desc_ur, req_ur = ur.DOCUMENTS_UR.get(d.name, ("", "", ""))
        fill(d, "name_ur", name_ur)
        fill(d, "description_ur", desc_ur)
        fill(d, "required_for_ur", req_ur)
    db.session.commit()


def _seed_serverless_database():
    """Fill a fresh /tmp database with the sample data on a cold start.
    The admin password comes from the ADMIN_PASSWORD environment variable;
    without it a random password is used, so nobody can log in."""
    import secrets

    from .data.seeder import seed_database
    from .models import Program

    if Program.query.count() == 0:
        seed_database(admin_username=os.environ.get("ADMIN_USERNAME", "admin"),
                      admin_password=os.environ.get("ADMIN_PASSWORD") or secrets.token_urlsafe(24))


def create_app(config_overrides: dict = None) -> Flask:
    # On Vercel (serverless) only /tmp is writable, so the database and the
    # instance folder live there; data resets when a new instance starts.
    on_vercel = bool(os.environ.get("VERCEL"))
    app = Flask(__name__, instance_relative_config=True,
                instance_path="/tmp/kum_instance" if on_vercel else None)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.from_object(Config)
    app.config["SECRET_KEY"] = Config.load_secret_key(app.instance_path)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(app.instance_path, "chatbot.db"))
    if on_vercel:
        app.config["SESSION_COOKIE_SECURE"] = True
        app.config["REMEMBER_COOKIE_SECURE"] = True
    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .models import AdminUser

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(AdminUser, int(user_id))

    from .routes.admin import admin_bp
    from .routes.auth import auth_bp
    from .routes.chat import chat_bp
    app.register_blueprint(chat_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        db.create_all()
        _upgrade_database()
        if on_vercel:
            _seed_serverless_database()

    from .nlp.engine import ChatEngine
    app.extensions["chat_engine"] = ChatEngine(
        threshold=app.config["CONFIDENCE_THRESHOLD"],
        suggestion_min=app.config["SUGGESTION_MIN"])

    @app.context_processor
    def inject_settings():
        from .nlp.responses import get_settings
        try:
            return {"site": get_settings()}
        except Exception:   # e.g. before tables exist
            from .nlp.responses import DEFAULT_SETTINGS
            return {"site": DEFAULT_SETTINGS}

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
        return response

    @app.cli.command("create-admin")
    @click.argument("username")
    @click.password_option()
    def create_admin(username, password):
        """Create an admin user, or reset an existing user's password."""
        user = AdminUser.query.filter_by(username=username).first()
        if user is None:
            user = AdminUser(username=username)
            db.session.add(user)
        user.set_password(password)
        db.session.commit()
        click.echo(f"Admin user '{username}' saved.")

    return app
