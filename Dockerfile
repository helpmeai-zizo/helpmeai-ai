FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends default-jdk-headless && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py engine.py teacher.py TextStats.java start.sh ./
RUN javac TextStats.java
CMD ["sh", "start.sh"]
