"""Admin authentication: login (with brute-force lock), logout, change password."""
import time
from urllib.parse import urlparse

from flask import (Blueprint, current_app, flash, redirect, render_template, request,
                   session, url_for)
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..forms import ChangePasswordForm, LoginForm
from ..models import AdminUser

auth_bp = Blueprint("auth", __name__)

# ip -> (failed_count, time_of_first_failure). In memory: resets on restart.
_failed_logins = {}


def _is_locked(ip):
    entry = _failed_logins.get(ip)
    if not entry:
        return False
    count, first = entry
    window = current_app.config["LOGIN_LOCK_MINUTES"] * 60
    if time.time() - first > window:
        _failed_logins.pop(ip, None)
        return False
    return count >= current_app.config["MAX_LOGIN_ATTEMPTS"]


def _record_failure(ip):
    count, first = _failed_logins.get(ip, (0, time.time()))
    _failed_logins[ip] = (count + 1, first)


def _safe_next(target):
    """Only allow redirects to pages on this site (prevents open redirects)."""
    if not target:
        return None
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc or not target.startswith("/") or target.startswith("//"):
        return None
    return target


@auth_bp.route("/admin/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))
    form = LoginForm()
    ip = request.remote_addr or "unknown"
    if request.method == "POST" and _is_locked(ip):
        flash(f"Too many failed attempts. Try again in "
              f"{current_app.config['LOGIN_LOCK_MINUTES']} minutes.", "danger")
        return render_template("admin/login.html", form=form), 429
    if form.validate_on_submit():
        user = AdminUser.query.filter_by(username=form.username.data.strip()).first()
        if user and user.check_password(form.password.data):
            _failed_logins.pop(ip, None)
            session.clear()             # new session after login (prevents session fixation)
            login_user(user)
            session.permanent = True
            flash("Welcome back!", "success")
            return redirect(_safe_next(request.args.get("next")) or url_for("admin.dashboard"))
        _record_failure(ip)
        flash("Invalid username or password.", "danger")
    return render_template("admin/login.html", form=form)


@auth_bp.post("/admin/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/admin/password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Current password is incorrect.", "danger")
        else:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash("Password changed.", "success")
            return redirect(url_for("admin.dashboard"))
    return render_template("admin/password.html", form=form)
