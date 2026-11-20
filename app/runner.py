import ast
import json
import os
import subprocess
import sys
import tempfile

TIMEOUT_SECONDS = 5
MEMORY_LIMIT_BYTES = 128 * 1024 * 1024 # 128MB per submission

def _limit_resources():
    """Runs in the child process before the student's code starts (Linux/macOS only)."""
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT_BYTES, MEMORY_LIMIT_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (TIMEOUT_SECONDS + 1, TIMEOUT_SECONDS + 1))
    resource.setrlimit(resource.RLIMIT_FSIZE, (10 * 1024 * 1024, 10 * 1024 * 1024))

# This script runs in a separate Python process, next to the student's file.
# It loads the file, then evaluates every test expression and compares the
# result with the expected value. Results go to results.json, not stdout,
# so prints in the student's code cannot break anything.
HARNESS = '''
import ast, json, runpy, sys

with open("tests.json") as f:
    tests = json.load(f)

results = []
try:
    namespace = runpy.run_path("solution.py")
    load_error = None
except BaseException as e:
    namespace = {}
    load_error = type(e).__name__ + ": " + str(e)

for t in tests:
    if load_error:
        results.append({"name": t["name"], "passed": False,
                        "message": "Could not load your file. " + load_error})
        continue
    try:
        actual = eval(t["name"], dict(namespace))
        expected = ast.literal_eval(t["expected"])
        if actual == expected and type(actual) == type(expected):
            results.append({"name": t["name"], "passed": True, "message": ""})
        else:
            results.append({"name": t["name"], "passed": False,
                            "message": "Expected " + repr(expected) + ", got " + repr(actual) + "."})
    except BaseException as e:
        results.append({"name": t["name"], "passed": False,
                        "message": type(e).__name__ + ": " + str(e)})

with open("results.json", "w") as f:
    json.dump(results, f)
'''


def _all_failed(test_cases, message):
    return [{"name": t.name, "passed": False, "message": message} for t in test_cases]


def run_tests(code_bytes, test_cases):
    """Run the student's code against a task's test cases.

    Returns a list of {"name": str, "passed": bool, "message": str},
    one per test case, in the same order as test_cases.
    """
    with tempfile.TemporaryDirectory() as workdir:
        with open(os.path.join(workdir, "solution.py"), "wb") as f:
            f.write(code_bytes)
        with open(os.path.join(workdir, "harness.py"), "w") as f:
            f.write(HARNESS)
        with open(os.path.join(workdir, "tests.json"), "w") as f:
            json.dump([{"name": t.name, "expected": t.expected} for t in test_cases], f)

        try:
            subprocess.run(
                [sys.executable, "harness.py"],
                cwd=workdir,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=TIMEOUT_SECONDS,
                preexec_fn=_limit_resources if os.name == "posix" else None,
            )
        except subprocess.TimeoutExpired:
            return _all_failed(test_cases, f"Timed out after {TIMEOUT_SECONDS} seconds (infinite loop?).")

        try:
            with open(os.path.join(workdir, "results.json")) as f:
                return json.load(f)
        except (OSError, ValueError):
            return _all_failed(test_cases, "Your code stopped the test run before it finished.")
