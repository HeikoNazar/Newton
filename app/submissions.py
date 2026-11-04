from flask import (
    Blueprint, abort, flash, redirect, render_template, request, url_for,
)
from werkzeug.utils import secure_filename

from . import mock_data
from .auth import login_required

bp = Blueprint("submissions", __name__)


@bp.route("/")
@login_required
def upload_page():
    return render_template(
        "upload.html",
        tasks=mock_data.TASKS,
        selected=request.args.get("task", type=int),
        recent=mock_data.recent_submissions(4),
    )


@bp.route("/upload", methods=["POST"])
@login_required
def upload():
    task = mock_data.get_task(request.form.get("task_id", type=int))
    if task is None:
        flash("Choose a task before uploading.", "error")
        return redirect(url_for("submissions.upload_page"))

    file = request.files.get("file")
    if file is None or file.filename == "":
        flash("Choose a Python file to upload.", "error")
        return redirect(url_for("submissions.upload_page", task=task["id"]))

    filename = secure_filename(file.filename)
    if not filename.lower().endswith(".py"):
        flash("Only .py files are accepted.", "error")
        return redirect(url_for("submissions.upload_page", task=task["id"]))

    content = file.read()
    try:
        content.decode("utf-8")
    except UnicodeDecodeError:
        flash("The file could not be read as text. Save it as UTF-8 and try again.", "error")
        return redirect(url_for("submissions.upload_page", task=task["id"]))

    # MOCK: swap this for the real test runner.
    submission = mock_data.add_submission(filename, task, content)
    return redirect(
        url_for("submissions.view_submission", submission_id=submission["id"])
    )


@bp.route("/submissions/<int:submission_id>")
@login_required
def view_submission(submission_id):
    submission = mock_data.get_submission(submission_id)
    if submission is None:
        abort(404)
    task = mock_data.get_task(submission["task_id"])
    return render_template(
        "submitted.html",
        submission=submission,
        tiles=mock_data.strip_for(task, submission),
    )


@bp.route("/tasks")
@login_required
def tasks():
    rows = mock_data.task_overview()
    return render_template(
        "tasks.html",
        rows=rows,
        done_count=sum(1 for r in rows if r["done"]),
    )
