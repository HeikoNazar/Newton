from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, User

bp = Blueprint("auth", __name__)

def _safe_next(target):
    """Only allow redirects to internal application paths."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("submissions.upload_page")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("submissions.upload_page"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Enter your username and password.", "error")
            return render_template("login.html", username=username), 400

        user = User.query.filter_by(username=username).first()

        # If user does not exist yet, auto-register them with hashed password
        if not user:
            user = User(
                username=username,
                password_hash=generate_password_hash(password)
            )
            db.session.add(user)
            db.session.commit()
        elif not check_password_hash(user.password_hash, password):
            flash("Invalid credentials.", "error")
            return render_template("login.html", username=username), 400

        login_user(user)
        return redirect(_safe_next(request.args.get("next")))

    return render_template("login.html", username="")

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
