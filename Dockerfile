FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run as a normal user, not root. The instance folder holds the SQLite database.
RUN useradd --uid 1000 --create-home appuser \
    && mkdir -p instance \
    && chown -R appuser /app
USER appuser

EXPOSE 5000

# One worker, several threads: SQLite and database setup stay simple.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app:create_app()"]

