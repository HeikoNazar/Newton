FROM python:3.11.9-slim
WORKDIR /app

RUN mkdir -p /app/instance

COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
ENV FLASK_APP=app
CMD ["flask", "run", "--host=0.0.0.0"]
