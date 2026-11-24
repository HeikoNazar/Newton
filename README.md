# Newton Group 2 — Coding Task & Submission Platform

A containerized Flask web application where users can log in, browse coding tasks, upload solutions, and execute code submissions within CPU and memory limits, backed by SQLite persistence and Docker Compose.

## Prerequisites
* Git
* Docker & Docker Compose
* `make`
* python version: python3.11.9

## Quickstart

**1. Clone the repository**
```bash
git clone [https://gitlab.computing.dcu.ie/nazarii.heiko2/group2.git](https://gitlab.computing.dcu.ie/nazarii.heiko2/group2.git)
cd group2
```

**2. Build the Docker image**
```bash
make build
```

**3. Run the automated tests** *(builds the image and runs `pytest -v` inside Docker)*
```bash
make test
```

**4. Start the application**
```bash
make run
```
Once running, open **`http://localhost:5000`** in your browser.

**5. Stop and clean up** *(stops containers, deletes the `db-data` volume, and clears cache)*
```bash
make clean
```

## Who Did What

* **Nazarii Heiko:** A0008366 Initial Flask setup, frontend UI (`templates/`, `static/`), initial `Dockerfile`, resource-limited code runner (`runner.py`), and bug fixes.
* **Lee Harte:** A00066628 SQLite database layer (`models.py`, `db_service.py`), auth and submission routes, `docker-compose.yml`, `Makefile` targets, and CI/CD Docker setup.
* **Ciaran Geraghty:** A000073638 Page and file-upload tests (`tests/test_pages.py`), CI test coverage, and Python version documentation.