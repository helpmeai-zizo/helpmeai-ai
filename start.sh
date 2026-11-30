#!/bin/sh
# One container, three parts:
#  - Java text tool on port 8081 (used by the Python service)
#  - Python AI engine on 127.0.0.1:5000 (only the website talks to it)
#  - PHP website on the public port (the outside world)
java -Xmx64m TextStats 8081 &
gunicorn app:app --bind 127.0.0.1:5000 --timeout 120 --workers 1 &
exec php -S 0.0.0.0:${PORT:-10000} -t /app/website
