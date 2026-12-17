"""Local demonstration complaints, physically separate from genuine NYC records."""
import hmac
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from fastapi import HTTPException, Request
from pydantic import BaseModel, Field, field_validator

Status = Literal['Submitted', 'In review', 'In progress', 'Resolved']
Team = Literal['Road Maintenance', 'Street Lighting', 'General Services', 'Waste Collection Demo Team']
LAHORE_CATEGORY = 'Non Collection of Waste'
LAHORE_AREA = 'Fictional Lahore Demo Area'
TRANSITIONS = {'Submitted': {'In review'}, 'In review': {'In progress', 'Resolved'},
               'In progress': {'In review', 'Resolved'}, 'Resolved': {'In review'}}


class Complaint(BaseModel):
    title: str = Field(min_length=5, max_length=120)
    category: Literal['Pothole', 'Street lighting', 'Other', 'Non Collection of Waste']
    description: str = Field(min_length=20, max_length=3000)
    location: str = Field(default='', max_length=160)

    @field_validator('title', 'description', 'location', mode='before')
    @classmethod
    def strip_text(cls, value):
        return value.strip() if isinstance(value, str) else value


class Tracking(BaseModel):
    tracking_number: str = Field(pattern=r'^DEMO-[A-F0-9]{24}$')


class Update(Tracking):
    status: Status
    note: str = Field(min_length=5, max_length=500)
    expected_version: int = Field(ge=1)

    @field_validator('note', mode='before')
    @classmethod
    def strip_note(cls, value):
        return value.strip() if isinstance(value, str) else value


class Assignment(Tracking):
    assigned_team: Team | None
    note: str = Field(min_length=5, max_length=500)
    expected_version: int = Field(ge=1)

    @field_validator('note', mode='before')
    @classmethod
    def strip_note(cls, value):
        return value.strip() if isinstance(value, str) else value


class DemoStore:
    def __init__(self, path, staff_key=None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        key_path = self.path.parent / 'demo-staff-key.txt'
        if staff_key:
            self.staff_key = staff_key
        elif os.getenv('RESOLVEAI_DEMO_STAFF_KEY'):
            self.staff_key = os.environ['RESOLVEAI_DEMO_STAFF_KEY']
        else:
            try:
                descriptor = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(descriptor, 'w', encoding='utf-8') as handle:
                    handle.write(secrets.token_urlsafe(32))
            except FileExistsError:
                pass
            self.staff_key = key_path.read_text(encoding='utf-8').strip()
        if not self.staff_key:
            raise ValueError('Demo staff key cannot be empty.')
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS complaints (
                    tracking_number TEXT PRIMARY KEY, title TEXT NOT NULL,
                    category TEXT NOT NULL, description TEXT NOT NULL, location TEXT NOT NULL,
                    status TEXT NOT NULL, version INTEGER NOT NULL, created_utc TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS updates (
                    id INTEGER PRIMARY KEY, tracking_number TEXT NOT NULL REFERENCES complaints(tracking_number),
                    status TEXT NOT NULL, note TEXT NOT NULL, created_utc TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS assignments (
                    id INTEGER PRIMARY KEY, tracking_number TEXT NOT NULL REFERENCES complaints(tracking_number),
                    previous_team TEXT, assigned_team TEXT, note TEXT NOT NULL, created_utc TEXT NOT NULL);
            ''')
            db.execute('BEGIN IMMEDIATE')
            columns = {row['name'] for row in db.execute('PRAGMA table_info(complaints)')}
            for column in ('assigned_team', 'city', 'demo_area'):
                if column not in columns:
                    db.execute(f'ALTER TABLE complaints ADD COLUMN {column} TEXT')

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys = ON')
        try:
            with db:
                yield db
        finally:
            db.close()

    def detail(self, db, number):
        row = db.execute('SELECT * FROM complaints WHERE tracking_number=?', (number,)).fetchone()
        if not row:
            raise HTTPException(404, 'Demo complaint not found. Check your tracking number.')
        return dict(row, source='local_demo', history=[dict(e) for e in db.execute(
            'SELECT status,note,created_utc FROM updates WHERE tracking_number=? ORDER BY id', (number,))],
            assignment_history=[dict(e) for e in db.execute(
                'SELECT previous_team,assigned_team,note,created_utc FROM assignments WHERE tracking_number=? ORDER BY id', (number,))])


def install_demo(app, path, session_token, staff_key=None):
    store = DemoStore(path, staff_key)

    def check_staff(request):
        if not hmac.compare_digest(request.headers.get('x-demo-staff-key', '').encode('utf-8'), store.staff_key.encode('utf-8')):
            raise HTTPException(403, 'A valid local demo staff key is required.')

    def check_write(request):
        if not hmac.compare_digest(request.headers.get('x-review-token', '').encode('utf-8'), session_token.encode('utf-8')):
            raise HTTPException(403, 'Refresh the page to obtain a valid local session token.')
        origin = request.headers.get('origin')
        if origin and origin != f'{request.url.scheme}://{request.headers.get("host")}':
            raise HTTPException(403, 'Cross-origin changes are forbidden.')

    @app.post('/api/demo/complaints', status_code=201)
    def submit(body: Complaint, request: Request):
        check_write(request)
        number = 'DEMO-' + secrets.token_hex(12).upper()
        now = datetime.now(timezone.utc).isoformat()
        city, area = ('Lahore', LAHORE_AREA) if body.category == LAHORE_CATEGORY else (None, None)
        with store.connect() as db:
            db.execute('INSERT INTO complaints (tracking_number,title,category,description,location,status,version,created_utc,city,demo_area) VALUES (?,?,?,?,?,?,?,?,?,?)',
                       (number, body.title, body.category, body.description, body.location, 'Submitted', 1, now, city, area))
            db.execute('INSERT INTO updates (tracking_number,status,note,created_utc) VALUES (?,?,?,?)',
                       (number, 'Submitted', 'Received by the local ResolveAI demo. Not sent to any authority.', now))
            db.execute('INSERT INTO assignments (tracking_number,previous_team,assigned_team,note,created_utc) VALUES (?,NULL,NULL,?,?)',
                       (number, 'Submitted unassigned in the local demo.', now))
            return store.detail(db, number)

    @app.post('/api/demo/track')
    def track(body: Tracking, request: Request):
        check_write(request)
        with store.connect() as db:
            return store.detail(db, body.tracking_number)

    @app.get('/api/demo/staff/complaints')
    def staff_list(request: Request, offset: int = 0, limit: int = 25, unassigned_only: bool = False):
        check_staff(request)
        if offset < 0 or not 1 <= limit <= 100:
            raise HTTPException(400, 'Invalid pagination.')
        with store.connect() as db:
            condition = ' WHERE assigned_team IS NULL' if unassigned_only else ''
            total = db.execute('SELECT count(*) FROM complaints' + condition).fetchone()[0]
            return {'source': 'local_demo', 'total': total, 'records': [dict(row) for row in db.execute(
                'SELECT * FROM complaints' + condition + ' ORDER BY created_utc DESC,tracking_number LIMIT ? OFFSET ?', (limit, offset))]}

    @app.post('/api/demo/staff/assignment')
    def assign(body: Assignment, request: Request):
        check_write(request)
        check_staff(request)
        with store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            current = store.detail(db, body.tracking_number)
            if current['version'] != body.expected_version:
                raise HTTPException(409, 'This complaint changed. Reload the staff queue before assigning.')
            if current['assigned_team'] == body.assigned_team:
                raise HTTPException(409, 'The complaint already has that assignment.')
            db.execute('UPDATE complaints SET assigned_team=?,version=version+1 WHERE tracking_number=?',
                       (body.assigned_team, body.tracking_number))
            db.execute('INSERT INTO assignments (tracking_number,previous_team,assigned_team,note,created_utc) VALUES (?,?,?,?,?)',
                       (body.tracking_number, current['assigned_team'], body.assigned_team, body.note, datetime.now(timezone.utc).isoformat()))
            return store.detail(db, body.tracking_number)

    @app.post('/api/demo/staff/status')
    def update(body: Update, request: Request):
        check_write(request)
        check_staff(request)
        with store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            current = store.detail(db, body.tracking_number)
            if current['version'] != body.expected_version:
                raise HTTPException(409, 'This complaint changed. Reload the staff queue before updating.')
            if body.status not in TRANSITIONS[current['status']]:
                raise HTTPException(409, 'Invalid status transition. Reload the queue and choose an allowed next status.')
            db.execute('UPDATE complaints SET status=?,version=version+1 WHERE tracking_number=?', (body.status, body.tracking_number))
            db.execute('INSERT INTO updates (tracking_number,status,note,created_utc) VALUES (?,?,?,?)',
                       (body.tracking_number, body.status, body.note, datetime.now(timezone.utc).isoformat()))
            return store.detail(db, body.tracking_number)
