"""C10 operational trials. Use ONLY a fresh disposable PostgreSQL database.

DATABASE_URL must name that database. No existing records are removed.
Run from the repository root; output is a compact evidence transcript.
"""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from src.database import Base, create_db_engine, create_session_factory
from src.models import Reservation


def main():
    engine = create_db_engine()
    Base.metadata.create_all(engine)
    Session = create_session_factory(engine)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    process = None
    log = tempfile.TemporaryFile(mode='w+')

    def call(method, path, body=None):
        req = Request(f'http://127.0.0.1:{port}{path}',
                      data=json.dumps(body).encode() if body is not None else None,
                      headers={'Content-Type': 'application/json'}, method=method)
        try:
            with urlopen(req, timeout=5) as response:
                return response.status, json.loads(response.read())
        except HTTPError as exc:
            raw = exc.read().decode()
            try:
                raw = json.loads(raw)
            except ValueError:
                pass
            return exc.code, raw

    def start(url):
        nonlocal process
        process = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'src.main:app',
                                    '--host', '127.0.0.1', '--port', str(port)],
                                   env={**os.environ, 'DATABASE_URL': url}, stdout=log, stderr=log)
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError('API exited during startup')
            try:
                if call('GET', '/')[0] == 200:
                    return
            except (URLError, OSError):
                time.sleep(.1)
        raise RuntimeError('API startup timed out')

    def stop():
        if process and process.poll() is None:
            process.terminate()
            process.wait(timeout=10)

    def states():
        with Session() as db:
            return [(r.id, r.state.value) for r in db.scalars(select(Reservation).order_by(Reservation.id))]

    def record(label, value):
        print(label + ': ' + json.dumps(value, default=str), flush=True)

    try:
        record('Started UTC', datetime.now(timezone.utc))
        record('Expected before execution', {
            'success': '201 DRAFT then 200 CONFIRMED, persisted in a fresh DB session',
            'conflict': '409 for overlapping losing request, no state change',
            'fault': 'invalid DB endpoint causes 500; no writes; restored endpoint permits reads',
            'restart': 'confirmed ID survives a real API process restart; new operation succeeds'})
        start(os.environ['DATABASE_URL'])
        status, user = call('POST', '/users', {'name': 'C10 Student', 'email': 'c10@example.test'})
        assert status == 201
        status, room = call('POST', '/rooms', {'name': 'C10 Room', 'location': 'Test', 'capacity': 6})
        assert status == 201
        day = (datetime.now(timezone.utc) + timedelta(days=7)).replace(hour=10, minute=0, second=0, microsecond=0)
        payload = dict(user_id=user['id'], room_id=room['id'], start_time=day.isoformat(),
                       end_time=(day+timedelta(hours=1)).isoformat(), number_of_people=4,
                       purpose='C10 disposable trial', join_queue=True)
        status, first = call('POST', '/reservations', payload)
        assert status == 201 and first['state'] == 'DRAFT'
        status, second = call('POST', '/reservations', payload)
        assert status == 201
        status, confirmed = call('POST', f"/reservations/{first['id']}/confirm")
        assert status == 200 and confirmed['state'] == 'CONFIRMED'
        before = states()
        assert (first['id'], 'CONFIRMED') in before
        record('Success HTTP / DB', [status, before])
        response = call('POST', f"/reservations/{second['id']}/confirm")
        assert response[0] == 409 and states() == before
        record('Conflict HTTP / DB', [response, states()])
        stop()
        # An invalid local test endpoint is the assignment's permitted fault alternative.
        start('postgresql+psycopg://c10@127.0.0.1:1/postgres?connect_timeout=2')
        response = call('POST', '/reservations', payload)
        assert response[0] == 500 and states() == before
        record('Invalid DB configuration HTTP / DB', [response, states()])
        stop()
        start(os.environ['DATABASE_URL'])
        status, restored = call('GET', f"/reservations/{first['id']}")
        assert status == 200 and restored['state'] == 'CONFIRMED'
        assert states() == before
        payload['start_time'] = (day+timedelta(hours=2)).isoformat()
        payload['end_time'] = (day+timedelta(hours=3)).isoformat()
        status, after = call('POST', '/reservations', payload)
        assert status == 201
        assert (after['id'], 'DRAFT') in states()
        record('Recovery/restart HTTP / DB', [status, states()])
        stop()
        log.seek(0)
        print('Relevant server events:')
        for line in log:
            if any(key in line for key in ('Application startup complete', 'Application shutdown complete',
                                            'database_failure', '500 Internal Server Error')):
                print(line.rstrip())
        print('C10: all four trials passed')
    finally:
        stop()
        log.close()
        engine.dispose()


if __name__ == '__main__':
    main()
