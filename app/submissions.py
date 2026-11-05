import os
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models import Task
from app.db_service import get_task, add_submission, get_submission, recent_submissions, task_overview

bp = Blueprint("submissions", __name__)

@bp.route("/")
@login_required
def upload_page():
    tasks = Task.query.all()
    selected_task_id = request.args.get("task", type=int)
    
    return render_template(
        "upload.html",
        tasks=tasks,
        selected=selected_task_id,
        recent=recent_submissions(4),
    )

@bp.route("/tasks")
@login_required
def tasks_page():
    return render_template("overview.html", items=task_overview())

@bp.route("/submission/<int:sub_id>")
@login_required
def submission_detail(sub_id):
    sub = get_submission(sub_id)
    if not sub:
        abort(404)
    return render_template("submission.html", sub=sub)
