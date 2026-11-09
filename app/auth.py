from functools import wraps

from flask import (
    Blueprint, flash, redirect, render_template, request, session, url_for,
)

bp = Blueprint("auth", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


@bp.app_context_processor
def inject_user():
    return {"current_user": session.get("user")}


def _safe_next(target):
    """Only allow redirects to paths inside this app."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("submissions.upload_page")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # MOCK: any non-empty username and password is accepted.
        # TODO: replace with a real user lookup and password hash check.
        if not username or not password:
            flash("Enter your username and password.", "error")
            return render_template("login.html", username=username), 400

        session.clear()
        session["user"] = username
        return redirect(_safe_next(request.args.get("next")))

    if "user" in session:
        return redirect(url_for("submissions.upload_page"))
    return render_template("login.html", username="")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
