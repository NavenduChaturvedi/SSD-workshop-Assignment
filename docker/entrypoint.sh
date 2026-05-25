#!/bin/sh
set -e

echo "Waiting for database to be ready..."
python - <<'PY'
import os, time, socket, sys
db = os.environ.get('DATABASE_URL','')
host = None
port = None
if '://' in db and '@' in db:
    try:
        hostport = db.split('@',1)[1].split('/',1)[0]
        if ':' in hostport:
            host, port = hostport.split(':',1)
            port = int(port)
        else:
            host = hostport
    except Exception:
        host = None

if not host:
    host = os.environ.get('DB_HOST','db')
if not port:
    try:
        port = int(os.environ.get('DB_PORT','5432'))
    except Exception:
        port = 5432

s = socket.socket()
for i in range(60):
    try:
        s.connect((host, port))
        s.close()
        print('Database reachable at %s:%s' % (host, port))
        break
    except Exception:
        time.sleep(1)
else:
    print('Timed out waiting for database', file=sys.stderr)
    sys.exit(1)
PY

echo "Starting server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
