"""Mock data for the frontend.

Everything the templates need comes from the functions in this file, so
replacing the mock with the real database and test runner means changing
this module (and the routes that call it), not the templates.

A test result has the shape the team agreed on:
    {"task": str, "test_name": str, "passed": bool, "message": str}
"""
import random
import zlib
from datetime import datetime, timedelta

TASKS = [
    {
        "id": 1,
        "title": "Add two numbers",
        "description": "Define add(a, b) that returns the sum of a and b.",
        "tests": [
            {"name": "add(2, 3)", "expected": 5},
            {"name": "add(-1, 1)", "expected": 0},
            {"name": "add(0, 0)", "expected": 0},
            {"name": "add(10, -4)", "expected": 6},
        ],
    },
    {
        "id": 2,
        "title": "Reverse a string",
        "description": "Define reverse_string(s) that returns s backwards.",
        "tests": [
            {"name": "reverse_string('abc')", "expected": "cba"},
            {"name": "reverse_string('')", "expected": ""},
            {"name": "reverse_string('a')", "expected": "a"},
            {"name": "reverse_string('Hello')", "expected": "olleH"},
        ],
    },
    {
        "id": 3,
        "title": "Count vowels",
        "description": "Define count_vowels(s) that returns how many vowels s contains.",
        "tests": [
            {"name": "count_vowels('hello')", "expected": 2},
            {"name": "count_vowels('xyz')", "expected": 0},
            {"name": "count_vowels('AEIOU')", "expected": 5},
        ],
    },
    {
        "id": 4,
        "title": "Find the maximum",
        "description": "Define find_max(nums) that returns the largest number in a list.",
        "tests": [
            {"name": "find_max([1, 5, 3])", "expected": 5},
            {"name": "find_max([-2, -8])", "expected": -2},
            {"name": "find_max([7])", "expected": 7},
        ],
    },
    {
        "id": 5,
        "title": "FizzBuzz",
        "description": "Define fizzbuzz(n) that returns 'Fizz', 'Buzz', 'FizzBuzz' or str(n).",
        "tests": [
            {"name": "fizzbuzz(15)", "expected": "FizzBuzz"},
            {"name": "fizzbuzz(3)", "expected": "Fizz"},
            {"name": "fizzbuzz(5)", "expected": "Buzz"},
            {"name": "fizzbuzz(7)", "expected": "7"},
        ],
    },
]

_SUBMISSIONS = []


def get_task(task_id):
    return next((t for t in TASKS if t["id"] == task_id), None)


def _failure_message(test):
    expected = test["expected"]
    got = expected + 1 if isinstance(expected, int) else None
    return f"Expected {expected!r}, got {got!r}."


def _create_submission(filename, task, flags, submitted_at):
    results = [
        {
            "task": task["title"],
            "test_name": test["name"],
            "passed": ok,
            "message": "" if ok else _failure_message(test),
        }
        for test, ok in zip(task["tests"], flags)
    ]
    submission = {
        "id": len(_SUBMISSIONS) + 1,
        "filename": filename,
        "task_id": task["id"],
        "task_title": task["title"],
        "submitted_at": submitted_at,
        "results": results,
        "passed": sum(flags),
        "total": len(flags),
        "all_passed": all(flags),
    }
    _SUBMISSIONS.append(submission)
    return submission


def add_submission(filename, task, content):
    """Pretend to run the tests. Results are repeatable for the same file.

    Put "# mock:pass" or "# mock:fail" in a file to force the outcome.
    """
    total = len(task["tests"])
    if b"# mock:pass" in content:
        flags = [True] * total
    elif b"# mock:fail" in content:
        flags = [False] * total
    else:
        rng = random.Random(zlib.crc32(content))
        flags = [rng.random() > 0.35 for _ in range(total)]
    return _create_submission(filename, task, flags, datetime.now())


def get_submission(submission_id):
    return next((s for s in _SUBMISSIONS if s["id"] == submission_id), None)


def recent_submissions(limit=4):
    return sorted(_SUBMISSIONS, key=lambda s: s["id"], reverse=True)[:limit]


def strip_for(task, submission):
    """One tile per test: 'pass', 'fail' or 'none' (not run yet)."""
    if submission is None:
        return [{"name": t["name"], "state": "none"} for t in task["tests"]]
    return [
        {"name": r["test_name"], "state": "pass" if r["passed"] else "fail"}
        for r in submission["results"]
    ]


def task_overview():
    rows = []
    for task in TASKS:
        subs = [s for s in _SUBMISSIONS if s["task_id"] == task["id"]]
        best = max(subs, key=lambda s: (s["passed"], s["id"]), default=None)
        latest = max(subs, key=lambda s: s["id"], default=None)
        rows.append(
            {
                "task": task,
                "attempts": len(subs),
                "best": best,
                "latest": latest,
                "done": any(s["all_passed"] for s in subs),
                "strip": strip_for(task, best),
            }
        )
    return rows


def _seed():
    now = datetime.now()
    _create_submission("add.py", TASKS[0], [True] * 4, now - timedelta(days=3))
    _create_submission("reverse.py", TASKS[1], [True, True, True, False], now - timedelta(days=2))
    _create_submission("vowels.py", TASKS[2], [True, False, False], now - timedelta(days=1, hours=2))
    _create_submission("find_max.py", TASKS[3], [True] * 3, now - timedelta(hours=5))


_seed()
