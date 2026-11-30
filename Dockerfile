FROM python:3.12-slim
# Java for the small text tool, PHP + PostgreSQL driver for the website.
RUN apt-get update && apt-get install -y --no-install-recommends \
        default-jdk-headless php-cli php-pgsql php-curl php-mbstring \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py engine.py teacher.py TextStats.java start.sh ./
COPY website ./website
RUN javac TextStats.java
CMD ["sh", "start.sh"]
