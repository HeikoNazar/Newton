from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.db_service import (
    get_task_by_filename, add_submission, get_submission, recent_submissions, task_overview,
)
from app.runner import run_tests

bp = Blueprint("submissions", __name__)


@bp.route("/")
@login_required
def upload_page():
    return render_template("upload.html", recent=recent_submissions(current_user.id, 4))


@bp.route("/upload", methods=["POST"])
@login_required
def upload():
    file = request.files.get("file")

    if file is None or not file.filename:
        flash("Choose a .py file to upload.", "error")
        return redirect(url_for("submissions.upload_page"))

    filename = secure_filename(file.filename)
    if not filename.lower().endswith(".py"):
        flash("Only .py files are accepted.", "error")
        return redirect(url_for("submissions.upload_page"))

    task = get_task_by_filename(filename)
    if task is None:
        flash(f"No task found for the file \"{filename}\". "
              "Check the file name on the Tasks page and try again.", "error")
        return redirect(url_for("submissions.upload_page"))

    code = file.read()
    if not code.strip():
        flash("That file is empty.", "error")
        return redirect(url_for("submissions.upload_page"))

    results = run_tests(code, task.tests)
    submission = add_submission(filename, task, results, user_id=current_user.id)
    return redirect(url_for("submissions.view_submission", submission_id=submission.id))


@bp.route("/tasks")
@login_required
def tasks():
    rows = task_overview(current_user.id)
    done_count = sum(1 for row in rows if row["done"])
    return render_template("tasks.html", rows=rows, done_count=done_count)


@bp.route("/submission/<int:submission_id>")
@login_required
def view_submission(submission_id):
    submission = get_submission(submission_id)
    if submission is None or submission.user_id != current_user.id:
        abort(404)

    tiles = [
        {"name": r.test_name, "state": "pass" if r.passed else "fail"}
        for r in submission.results
    ]
    return render_template("submitted.html", submission=submission, tiles=tiles)
