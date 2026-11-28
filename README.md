# Newton Group 2 — Coding Task & Submission Platform

A containerized Flask web app where users log in, browse coding tasks, upload
Python solutions, and see which tests pass. Submissions run in a separate
process with time and memory limits. Data is stored in SQLite, and the app runs
with Docker Compose.

## Features
- Login (new usernames are registered automatically)
- Upload page with drag and drop (`.py` files only, max 1 MB)
- Automatic test running with timeout, CPU and memory limits
- Result page for each submission with pass/fail per test
- Tasks page showing which tasks are done
- GitHub CI pipeline that runs the tests

## Prerequisites
- Git
- Docker and Docker Compose (Docker Desktop must be running)
- `make` (on Windows, use WSL or Git Bash)

No local Python installation is needed.

## Quickstart

```bash
git clone https://gitlab.computing.dcu.ie/nazarii.heiko2/group2.git
cd group2
make build
make run
```

Open **http://localhost:5000**. The database and the tasks are created
automatically on first start.

## Commands

| Command | What it does |
|---|---|
| `make build` | Builds the Docker image |
| `make run` | Starts the app on http://localhost:5000 (Ctrl+C to stop) |
| `make test` | Builds the image and runs `pytest -v` inside Docker |
| `make clean` | Stops containers and **deletes the database volume** (all users and submissions) |

## Routes

| Method | Path | Description |
|---|---|---|
| GET, POST | `/login` | Log in or register |
| GET | `/logout` | Log out |
| GET | `/` | Upload page |
| POST | `/upload` | Upload a `.py` file and run the tests |
| GET | `/tasks` | Task list with done / not done |
| GET | `/submissions/<id>` | Result of one submission |

## How it works
1. The user uploads a `.py` file on the main page.
2. The server checks the file type, size and task.
3. `runner.py` runs the code in a separate Python process (5 s timeout, 128 MB
   memory limit) and collects the results.
4. Results are saved in SQLite and shown on the submission page.

## Troubleshooting
- **Cannot connect to the Docker daemon:** start Docker Desktop.
- **Port 5000 is already in use:** change the port mapping in
  `docker-compose.yml` to `"8080:5000"` and open http://localhost:8080.

## Known limitations
- Submissions run in the same container as the app. A production system
  should run each submission in its own isolated container.
- Passwords and sessions use Flask defaults. Set `SECRET_KEY` as an
  environment variable when deploying.

## Who Did What

| Member | Contribution |
|---|---|
| Nazarii Heiko | Initial Flask setup, frontend UI (`templates/`, `static/`), CI Docker setup, resource-limited code runner (`runner.py`), bug fixes |
| Lee Harte |  SQLite database layer (`models.py`, `db_service.py`), auth and submission routes, `docker-compose.yml`, Makefile targets |
| Ciaran Geraghty | Page and upload tests (`tests/test_pages.py`), CI test coverage, Python version documentation |
