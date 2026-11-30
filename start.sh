#!/bin/sh
# Start the small Java service in the background, then the Python service.
java -Xmx64m TextStats 8081 &
exec gunicorn app:app --bind 0.0.0.0:${PORT:-10000} --timeout 120 --workers 1
