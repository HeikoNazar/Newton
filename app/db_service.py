from datetime import datetime
from app.models import db, Task, Submission, TestResult

def get_task_by_filename(filename):
    return Task.query.filter(db.func.lower(Task.filename) == filename.lower()).first()

def add_submission(filename, task, test_results, user_id=None):
    task_id = task.id if hasattr(task, 'id') else task['id']
    submission = Submission(
        filename=filename,
        task_id=task_id,
        user_id=user_id,
        submitted_at=datetime.utcnow()
    )
    db.session.add(submission)
    db.session.flush()

    for r in test_results:
        res = TestResult(
            submission_id=submission.id,
            test_name=r.get("name") or r.get("test_name"),
            passed=r["passed"],
            message=r.get("message", "")
        )
        db.session.add(res)

    db.session.commit()
    return submission

def get_submission(submission_id):
    return Submission.query.get(submission_id)

def recent_submissions(user_id, limit=4):
    return (Submission.query.filter_by(user_id=user_id)
            .order_by(Submission.submitted_at.desc()).limit(limit).all())

def strip_for(task, submission):
    if submission is None:
        return [{"name": t.name, "state": "none"} for t in task.tests]
    
    result_map = {r.test_name: r.passed for r in submission.results}
    return [
        {"name": t.name, "state": "pass" if result_map.get(t.name, False) else "fail"}
        for t in task.tests
    ]

def task_overview(user_id):
    tasks = Task.query.order_by(Task.id).all()
    overview = []
    
    for task in tasks:
        subs = Submission.query.filter_by(task_id=task.id, user_id=user_id).all()
        best = max(subs, key=lambda s: (s.passed, s.id), default=None)
        latest = max(subs, key=lambda s: s.id, default=None)
        
        overview.append({
            "task": task,
            "attempts": len(subs),
            "best": best,
            "latest": latest,
            "done": any(s.all_passed for s in subs),
            "strip": strip_for(task, best),
        })
    return overview

def get_task_by_filename(filename):
    return Task.query.filter_by(filename=filename).first()
