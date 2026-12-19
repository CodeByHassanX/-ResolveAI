"""Local-only research dashboard and human review audit API."""
import hmac
from contextlib import contextmanager
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware
from resolveai.core import Snapshot, flags, interval_hours
from resolveai.demo import install_demo

ROOT = Path(__file__).resolve().parents[1]


class Review(BaseModel):
    request_id: str = Field(min_length=1, max_length=40)
    decision: Literal['reviewed', 'needs_followup', 'dismissed']
    note: str = Field(min_length=3, max_length=500)


def create_app(data_dir=None, state_path=None, demo_state_path=None, staff_key=None):
    app = FastAPI(title='ResolveAI research prototype', version='0.1.0', docs_url=None, redoc_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=['localhost', '127.0.0.1', 'testserver', 'resolveai'])
    token = secrets.token_urlsafe(32)
    directory = Path(data_dir or os.getenv('RESOLVEAI_DATA_DIR', ROOT / 'data/extracts/nyc311_dot_pothole_2025_01'))
    try:
        snapshot = Snapshot(directory)
    except FileNotFoundError:
        snapshot = None
    database = Path(state_path or ROOT / 'data/state/reviews.sqlite3')
    install_demo(app, demo_state_path or database.parent / 'demo-complaints.sqlite3', token, staff_key)

    def data():
        if snapshot is None:
            raise HTTPException(503, 'No local snapshot. Run the documented extraction first.')
        return snapshot

    @contextmanager
    def connect():
        database.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(database, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                connection.execute('CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY, request_id TEXT NOT NULL, decision TEXT NOT NULL, note TEXT NOT NULL, created_utc TEXT NOT NULL)')
                yield connection
        finally:
            connection.close()

    @app.middleware('http')
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Cache-Control'] = 'no-store'
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'"
        return response

    @app.get('/')
    def home():
        return FileResponse(ROOT / 'web/demo.html')

    @app.get('/research')
    def research_page():
        return FileResponse(ROOT / 'web/index.html')

    @app.get('/i18n.js')
    def languages():
        return FileResponse(ROOT / 'web/i18n.js', media_type='application/javascript')

    @app.get('/languages.css')
    def language_styles():
        return FileResponse(ROOT / 'web/languages.css', media_type='text/css')

    @app.get('/app.js')
    def javascript():
        return FileResponse(ROOT / 'web/app.js', media_type='application/javascript')

    @app.get('/style.css')
    def stylesheet():
        return FileResponse(ROOT / 'web/style.css', media_type='text/css')

    @app.get('/demo')
    def demo_page():
        return FileResponse(ROOT / 'web/demo.html')

    @app.get('/demo.js')
    def demo_javascript():
        return FileResponse(ROOT / 'web/demo.js', media_type='application/javascript')

    @app.get('/demo.css')
    def demo_stylesheet():
        return FileResponse(ROOT / 'web/demo.css', media_type='text/css')

    @app.get('/demo/submit')
    def submit_page():
        return FileResponse(ROOT / 'web/submit.html')

    @app.get('/demo/track')
    def track_page():
        return FileResponse(ROOT / 'web/track.html')

    @app.get('/demo/staff')
    def staff_page():
        return FileResponse(ROOT / 'web/staff.html')

    @app.get('/health')
    def health():
        return {'status': 'ok' if snapshot else 'data_unavailable', 'data_loaded': snapshot is not None}

    @app.get('/api/summary')
    def summary():
        return data().summary()

    @app.get('/api/records')
    def records(status: str = '', q: str = '', flagged: bool = False, offset: int = 0, limit: int = 50):
        if offset < 0 or not 1 <= limit <= 200 or len(q) > 200 or len(status) > 50:
            raise HTTPException(400, 'Invalid pagination or filter length.')
        selected = data().select(status, q, flagged)
        return {'total': len(selected), 'offset': offset,
                'records': [dict(row, review_flags=flags(row), calendar_hours=interval_hours(row)) for row in selected[offset:offset + limit]]}

    @app.get('/api/workflow/review-queue')
    def workflow():
        selected = [r for r in data().rows if flags(r)]
        return {'purpose': 'Human interpretation only; no agency action or message is sent.',
                'records': [{'request_id': r['unique_key'], 'flags': flags(r)} for r in selected]}

    @app.get('/api/session')
    def session():
        return {'review_token': token}

    @app.get('/api/reviews')
    def reviews():
        with connect() as connection:
            return [dict(row) for row in connection.execute('SELECT * FROM reviews ORDER BY id DESC LIMIT 100')]

    @app.post('/api/reviews')
    async def save_review(review: Review, request: Request):
        if not hmac.compare_digest(request.headers.get('x-review-token', ''), token):
            raise HTTPException(403, 'Missing or invalid local review token.')
        origin = request.headers.get('origin')
        if origin and origin != f'{request.url.scheme}://{request.headers.get("host")}':
            raise HTTPException(403, 'Cross-origin changes are forbidden.')
        if review.request_id not in data().by_id or not flags(data().by_id[review.request_id]):
            raise HTTPException(400, 'Only flagged records can be reviewed.')
        if not review.note.strip():
            raise HTTPException(400, 'A meaningful note is required.')
        with connect() as connection:
            cursor = connection.execute('INSERT INTO reviews (request_id, decision, note, created_utc) VALUES (?, ?, ?, ?)',
                                        (review.request_id, review.decision, review.note.strip(), datetime.now(timezone.utc).isoformat()))
            identifier = cursor.lastrowid
        return {'id': identifier, 'saved_locally': True, 'agency_record_changed': False}

    return app


app = create_app()
