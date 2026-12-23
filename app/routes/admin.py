"""Admin panel: dashboard, knowledge-base CRUD, logs, unanswered questions, feedback.

All routes require login (see require_login). All POST forms are CSRF-protected.
The chatbot engine notices database changes by itself (engine._signature), so
saved changes show up in the next answer without restarting the server.
"""
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..forms import (DeadlineForm, DocumentForm, EligibilityForm, FAQForm, FeeForm, ProgramForm,
                     SettingForm)
from ..models import (FAQ, TOPIC_LABELS, ChatLog, Deadline, Document, Eligibility, Fee, Feedback,
                      Program, Setting)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
@login_required
def require_login():
    """Runs before every /admin route; login_required redirects guests to the login page."""
    return None


def _money(v):
    return f"Rs {int(v or 0):,}"


def _short(text, n=90):
    text = text or ""
    return text if len(text) <= n else text[: n - 1] + "…"


# Configuration for the generic list/create/edit/delete pages.
ENTITIES = {
    "programs": dict(
        model=Program, form=ProgramForm, title="Programs", singular="program",
        order=Program.code,
        columns=[("Code", lambda o: o.code), ("Name", lambda o: o.name),
                 ("Duration", lambda o: o.duration), ("Seats", lambda o: o.seats or "-"),
                 ("Shift", lambda o: o.shift)],
        help="Deleting a program also deletes its fee and eligibility records."),
    "fees": dict(
        model=Fee, form=FeeForm, title="Fee structure", singular="fee record",
        order=Fee.program_id,
        columns=[("Program", lambda o: o.program.code if o.program else "-"),
                 ("Admission fee", lambda o: _money(o.admission_fee)),
                 ("Tuition / semester", lambda o: _money(o.tuition_per_semester)),
                 ("Other / semester", lambda o: _money(o.other_charges)),
                 ("1st semester total", lambda o: _money(o.first_semester_total))],
        help="One fee record per program."),
    "eligibility": dict(
        model=Eligibility, form=EligibilityForm, title="Eligibility criteria",
        singular="eligibility record", order=Eligibility.program_id,
        columns=[("Program", lambda o: o.program.code if o.program else "-"),
                 ("Min %", lambda o: f"{o.min_percentage}%"),
                 ("Entry test", lambda o: "Yes" if o.entry_test_required else "No"),
                 ("Criteria", lambda o: _short(o.criteria))],
        help="One eligibility record per program."),
    "deadlines": dict(
        model=Deadline, form=DeadlineForm, title="Deadlines & dates", singular="deadline",
        order=Deadline.date,
        columns=[("Date", lambda o: o.date.strftime("%d %b %Y")
                  + (" (passed)" if o.date < date.today() else "")),
                 ("Title", lambda o: o.title), ("Session", lambda o: o.session),
                 ("Description", lambda o: o.description)]),
    "documents": dict(
        model=Document, form=DocumentForm, title="Required documents", singular="document",
        order=Document.id,
        columns=[("Document", lambda o: o.name), ("Description", lambda o: o.description),
                 ("Required for", lambda o: o.required_for)]),
    "faqs": dict(
        model=FAQ, form=FAQForm, title="FAQs", singular="FAQ", order=FAQ.topic,
        searchable=True,
        columns=[("Topic", lambda o: TOPIC_LABELS.get(o.topic, o.topic)),
                 ("Question", lambda o: o.question),
                 ("Wordings", lambda o: len(o.phrasings())),
                 ("Program", lambda o: o.program.code if o.program else "-"),
                 ("Active", lambda o: "Yes" if o.active else "No")],
        help="Add several wordings (English + Roman Urdu) to each FAQ for better matching."),
    "settings": dict(
        model=Setting, form=SettingForm, title="Contact & settings", singular="setting",
        order=Setting.id, can_create=False, can_delete=False,
        columns=[("Setting", lambda o: o.label or o.key), ("Value", lambda o: _short(o.value, 120))],
        help="These values are shown in chatbot answers (e.g. the contact details)."),
}


def _cfg(entity):
    cfg = ENTITIES.get(entity)
    if cfg is None:
        abort(404)
    return cfg


# ------------------------------------------------------------------ dashboard
@admin_bp.route("/")
def dashboard():
    total = ChatLog.query.count()
    answered = ChatLog.query.filter_by(answered=True).count()
    unanswered_open = ChatLog.query.filter_by(answered=False, resolved=False).count()
    up = Feedback.query.filter_by(rating=1).count()
    down = Feedback.query.filter_by(rating=-1).count()

    topic_rows = (db.session.query(ChatLog.topic, func.count(ChatLog.id))
                  .filter(ChatLog.topic.notin_(["smalltalk"]))
                  .group_by(ChatLog.topic).order_by(func.count(ChatLog.id).desc()).limit(10).all())
    max_count = max([c for _, c in topic_rows], default=1)
    topics = [dict(label=TOPIC_LABELS.get(t, t), count=c, pct=round(100 * c / max_count))
              for t, c in topic_rows]

    program_counts = {}
    for (codes,) in db.session.query(ChatLog.programs).filter(ChatLog.programs != "").all():
        for code in codes.split(","):
            program_counts[code] = program_counts.get(code, 0) + 1
    top_programs = sorted(program_counts.items(), key=lambda kv: -kv[1])[:6]

    recent_unanswered = (ChatLog.query.filter_by(answered=False, resolved=False)
                         .order_by(ChatLog.created_at.desc()).limit(5).all())
    stats = dict(
        total=total, answered=answered, unanswered_open=unanswered_open,
        answer_rate=round(100 * answered / total, 1) if total else 0,
        up=up, down=down,
        satisfaction=round(100 * up / (up + down), 1) if (up + down) else None,
        programs=Program.query.count(), faqs=FAQ.query.count(),
    )
    return render_template("admin/dashboard.html", stats=stats, topics=topics,
                           top_programs=top_programs, recent_unanswered=recent_unanswered)


# ------------------------------------------------------------------ generic CRUD
@admin_bp.route("/<entity>/")
def entity_list(entity):
    cfg = _cfg(entity)
    query = cfg["model"].query
    q = request.args.get("q", "").strip()
    if q and cfg.get("searchable"):
        like = f"%{q}%"
        query = query.filter(db.or_(FAQ.question.ilike(like), FAQ.alt_questions.ilike(like),
                                    FAQ.answer.ilike(like)))
    items = query.order_by(cfg["order"]).all()
    rows = [(item.id, [fn(item) for _, fn in cfg["columns"]]) for item in items]
    return render_template("admin/list.html", entity=entity, cfg=cfg, rows=rows,
                           headers=[h for h, _ in cfg["columns"]], q=q)


def _save(entity, cfg, item, form, is_new):
    form.populate_obj(item)
    if hasattr(item, "program_id") and isinstance(item, FAQ) and not item.program_id:
        item.program_id = None
    if isinstance(item, Program):
        item.code = item.code.strip().upper()
    if is_new:
        db.session.add(item)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if entity in ("fees", "eligibility"):
            flash("This program already has a record. Edit the existing one instead.", "danger")
        else:
            flash("This value already exists (it must be unique).", "danger")
        return False
    flash(f"{cfg['singular'].capitalize()} saved. The chatbot is using it now.", "success")
    return True


@admin_bp.route("/<entity>/new", methods=["GET", "POST"])
def entity_new(entity):
    cfg = _cfg(entity)
    if not cfg.get("can_create", True):
        abort(404)
    form = cfg["form"]()
    if form.validate_on_submit():
        if _save(entity, cfg, cfg["model"](), form, is_new=True):
            return redirect(url_for("admin.entity_list", entity=entity))
    return render_template("admin/form.html", form=form, cfg=cfg, entity=entity,
                           heading=f"Add {cfg['singular']}")


@admin_bp.route("/<entity>/<int:item_id>/edit", methods=["GET", "POST"])
def entity_edit(entity, item_id):
    cfg = _cfg(entity)
    item = db.session.get(cfg["model"], item_id) or abort(404)
    form = cfg["form"](obj=item)
    if request.method == "GET" and isinstance(item, FAQ) and item.program_id is None:
        form.program_id.data = 0
    if form.validate_on_submit():
        if _save(entity, cfg, item, form, is_new=False):
            return redirect(url_for("admin.entity_list", entity=entity))
    heading = f"Edit {cfg['singular']}"
    if isinstance(item, Setting):
        heading = f"Edit setting: {item.label or item.key}"
    return render_template("admin/form.html", form=form, cfg=cfg, entity=entity, heading=heading)


@admin_bp.post("/<entity>/<int:item_id>/delete")
def entity_delete(entity, item_id):
    cfg = _cfg(entity)
    if not cfg.get("can_delete", True):
        abort(404)
    item = db.session.get(cfg["model"], item_id) or abort(404)
    db.session.delete(item)
    db.session.commit()
    flash(f"{cfg['singular'].capitalize()} deleted.", "info")
    return redirect(url_for("admin.entity_list", entity=entity))


# ------------------------------------------------------------------ logs
@admin_bp.route("/logs")
def logs():
    status = request.args.get("status", "all")
    query = ChatLog.query
    if status == "answered":
        query = query.filter_by(answered=True)
    elif status == "unanswered":
        query = query.filter_by(answered=False)
    page = query.order_by(ChatLog.created_at.desc()).paginate(per_page=30, error_out=False)
    return render_template("admin/logs.html", page=page, status=status, topic_labels=TOPIC_LABELS)


@admin_bp.route("/unanswered")
def unanswered():
    items = (ChatLog.query.filter_by(answered=False, resolved=False)
             .order_by(ChatLog.created_at.desc()).all())
    return render_template("admin/unanswered.html", items=items)


@admin_bp.route("/unanswered/<int:log_id>/convert", methods=["GET", "POST"])
def convert_unanswered(log_id):
    log = db.session.get(ChatLog, log_id) or abort(404)
    form = FAQForm()
    if request.method == "GET":
        form.question.data = log.user_message
    if form.validate_on_submit():
        faq = FAQ()
        form.populate_obj(faq)
        if not faq.program_id:
            faq.program_id = None
        # Keep the student's original wording as an extra phrasing.
        if log.user_message.strip().lower() != faq.question.strip().lower():
            extra = (faq.alt_questions or "").strip()
            faq.alt_questions = (extra + "\n" + log.user_message).strip()
        db.session.add(faq)
        log.resolved = True
        db.session.commit()
        flash("New FAQ created. The chatbot can answer this question now.", "success")
        return redirect(url_for("admin.unanswered"))
    return render_template("admin/form.html", form=form, cfg=ENTITIES["faqs"], entity="faqs",
                           heading="Convert unanswered question to FAQ",
                           original_question=log.user_message)


@admin_bp.post("/unanswered/<int:log_id>/dismiss")
def dismiss_unanswered(log_id):
    log = db.session.get(ChatLog, log_id) or abort(404)
    log.resolved = True
    db.session.commit()
    flash("Question dismissed.", "info")
    return redirect(url_for("admin.unanswered"))


@admin_bp.route("/feedback")
def feedback():
    rating = request.args.get("rating", "all")
    query = Feedback.query.join(ChatLog)
    if rating == "up":
        query = query.filter(Feedback.rating == 1)
    elif rating == "down":
        query = query.filter(Feedback.rating == -1)
    items = query.order_by(Feedback.created_at.desc()).limit(300).all()
    return render_template("admin/feedback.html", items=items, rating=rating,
                           topic_labels=TOPIC_LABELS)
