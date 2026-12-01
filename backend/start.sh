#!/bin/sh
set -e

export PORT="${PORT:-3001}"

python -c "
import os, socket, time
host = os.environ.get('FLASK_DB_HOST', 'localhost')
port = int(os.environ.get('FLASK_DB_PORT', '3306'))
# A fresh MySQL instance on Tour de Cloud can take over 30 seconds to initialize.
for _ in range(90):
    try:
        socket.create_connection((host, port), timeout=2).close()
        break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit(f'Database not reachable at {host}:{port}')
"

exec python run.py
