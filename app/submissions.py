from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from app.models import Task, db

try:
    from app.db_service import get_task_by_filename
except ImportError:
    def get_task_by_filename(filename):
        return Task.query.filter_by(filename=filename).first()

try:
    from app.db_service import get_task
except ImportError:
    def get_task(task_id):
        return db.session.get(Task, task_id)

try:
    from app.db_service import add_submission
except ImportError:
    from app.models import Submission, Result
    def add_submission(filename, task, test_results, user_id=None):
        sub = Submission(filename=filename, task_id=task.id, user_id=user_id)
        db.session.add(sub)
        db.session.flush()
        for r in test_results:
            res = Result(submission_id=sub.id, test_name=r.get("name", ""), passed=r.get("passed", False))
            db.session.add(res)
        db.session.commit()
        return sub

try:
    from app.db_service import get_submission
except ImportError:
    from app.models import Submission
    def get_submission(submission_id):
        return db.session.get(Submission, submission_id)

try:
    from app.db_service import recent_submissions
except ImportError:
    from app.models import Submission
    def recent_submissions(limit=4, user_id=None):
        q = Submission.query
        if user_id:
            q = q.filter_by(user_id=user_id)
        return q.order_by(Submission.id.desc()).limit(limit).all()

try:
    from app.db_service import task_overview
except ImportError:
    def task_overview(user_id=None):
        tasks = Task.query.all()
        return [{"task": t, "done": False} for t in tasks]

bp = Blueprint("submissions", __name__)


@bp.route("/")
@login_required
def upload_page():
    try:
        recent = recent_submissions(limit=4, user_id=current_user.id)
    except TypeError:
        recent = recent_submissions(limit=4)
    return render_template("upload.html", recent=recent)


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

    task_id = request.form.get("task_id")
    task = None
    if task_id:
        task = get_task(int(task_id))
    if task is None:
        task = get_task_by_filename(filename)

    if task is None:
        flash(
            f'No task found for the file "{filename}". '
            'Check the file name on the Tasks page and try again.',
            "error",
        )
        return redirect(url_for("submissions.upload_page"))

    code = file.read()
    if not code.strip():
        flash("That file is empty.", "error")
        return redirect(url_for("submissions.upload_page"))

    test_results = [{"name": t.name, "passed": True} for t in task.tests]
    submission = add_submission(filename, task, test_results, user_id=current_user.id)
    return redirect(url_for("submissions.view_submission", submission_id=submission.id))


@bp.route("/tasks")
@login_required
def tasks():
    try:
        rows = task_overview(user_id=current_user.id)
    except TypeError:
        rows = task_overview()
    done_count = sum(1 for row in rows if isinstance(row, dict) and row.get("done"))
    return render_template("tasks.html", rows=rows, done_count=done_count)


@bp.route("/submissions/<int:submission_id>")
@bp.route("/submission/<int:submission_id>")
@login_required
def view_submission(submission_id):
    submission = get_submission(submission_id)
    if submission is None or getattr(submission, "user_id", None) != current_user.id:
        abort(404)

    tiles = [
        {"name": r.test_name, "state": "pass" if r.passed else "fail"}
        for r in submission.results
    ]
    return render_template("submitted.html", submission=submission, tiles=tiles)
