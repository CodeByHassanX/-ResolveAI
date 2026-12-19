"""Local demonstration complaints, physically separate from genuine NYC records."""
import hmac
import os
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal, get_args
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


class ResolutionAction(Tracking):
    resolution_id: int = Field(ge=1)
    expected_version: int = Field(ge=1)

    @field_validator('note', mode='before', check_fields=False)
    @classmethod
    def strip_note(cls, value):
        return value.strip() if isinstance(value, str) else value


class ReviewRequest(ResolutionAction):
    note: str = Field(min_length=20, max_length=1000)
    retry_token: str = Field(pattern=r'^[a-f0-9]{32}$')


class ReviewDecision(ResolutionAction):
    note: str = Field(min_length=5, max_length=500)
    outcome: Literal['Reopened', 'Not reopened']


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
                CREATE TABLE IF NOT EXISTS review_requests (
                    resolution_id INTEGER PRIMARY KEY REFERENCES updates(id),
                    retry_token TEXT NOT NULL UNIQUE, note TEXT NOT NULL, created_utc TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS review_decisions (
                    resolution_id INTEGER PRIMARY KEY REFERENCES review_requests(resolution_id),
                    outcome TEXT NOT NULL CHECK(outcome IN ('Reopened','Not reopened')),
                    note TEXT NOT NULL, created_utc TEXT NOT NULL);
                CREATE VIEW IF NOT EXISTS pending_requests AS
                    SELECT u.tracking_number, r.resolution_id FROM review_requests r
                    JOIN updates u ON u.id=r.resolution_id
                    LEFT JOIN review_decisions d USING(resolution_id)
                    WHERE d.resolution_id IS NULL;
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
        resolution = db.execute(
            "SELECT max(id) FROM updates WHERE tracking_number=? AND status='Resolved'", (number,)
        ).fetchone()[0]
        reviews = [dict(event) for event in db.execute("""
            SELECT r.resolution_id, u.created_utc AS resolved_utc, u.note AS resolution_note,
                   r.note, r.created_utc, coalesce(d.outcome,'Pending review') AS outcome,
                   d.note AS decision_note, d.created_utc AS decided_utc
            FROM updates u JOIN review_requests r ON r.resolution_id=u.id
            LEFT JOIN review_decisions d ON d.resolution_id=u.id
            WHERE u.tracking_number=? ORDER BY u.id""", (number,))]
        eligible = (row['status'] == 'Resolved' and resolution is not None
                    and row['category'] == LAHORE_CATEGORY and row['city'] == 'Lahore'
                    and row['demo_area'] == LAHORE_AREA)
        latest = reviews[-1] if reviews and reviews[-1]['resolution_id'] == resolution else None
        history = db.execute('SELECT status,note,created_utc FROM updates WHERE tracking_number=? ORDER BY id',
                             (number,))
        assignments = db.execute('SELECT previous_team,assigned_team,note,created_utc FROM assignments '
                                 'WHERE tracking_number=? ORDER BY id', (number,))
        return dict(row, source='local_demo', resolution_id=resolution, review_history=reviews,
                    can_request_review=eligible and latest is None,
                    pending_review=bool(eligible and latest and latest['outcome'] == 'Pending review'),
                    history=[dict(event) for event in history],
                    assignment_history=[dict(event) for event in assignments])


def complaint_analytics(db, today):
    """All demo reports in the staff queue's read transaction, before filters."""
    counts = {status: 0 for status in get_args(Status)}
    workload = {team: 0 for team in (*get_args(Team), 'Unassigned')}
    for status, team, count in db.execute(
            'SELECT status, assigned_team, count(*) FROM complaints GROUP BY status, assigned_team'):
        counts[status] += count
        if status != 'Resolved':
            workload[team or 'Unassigned'] += count

    first = today - timedelta(days=6)
    daily = {(first + timedelta(days=i)).isoformat(): 0 for i in range(7)}
    for day, count in db.execute("""
            SELECT date(created_utc), count(*) FROM complaints
            WHERE date(created_utc) BETWEEN ? AND ? GROUP BY date(created_utc)
            """, (first.isoformat(), today.isoformat())):
        daily[day] = count
    return {'total': sum(counts.values()), 'open': sum(workload.values()),
            'status_counts': counts, 'open_by_team': workload, 'daily_submissions_utc': daily}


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
            db.execute('BEGIN')
            return store.detail(db, body.tracking_number)

    @app.get('/api/demo/staff/complaints')
    def staff_list(request: Request, offset: int = 0, limit: int = 25,
                   unassigned_only: bool = False, pending_only: bool = False):
        check_staff(request)
        if offset < 0 or not 1 <= limit <= 100:
            raise HTTPException(400, 'Invalid pagination.')
        with store.connect() as db:
            db.execute('BEGIN')
            pending = db.execute('SELECT count(*) FROM pending_requests').fetchone()[0]
            query = (' FROM complaints c LEFT JOIN pending_requests p USING(tracking_number)'
                     ' WHERE (?=0 OR assigned_team IS NULL) AND (?=0 OR p.resolution_id IS NOT NULL)')
            filters = (unassigned_only, pending_only)
            total = db.execute('SELECT count(*)' + query, filters).fetchone()[0]
            records = db.execute(
                'SELECT c.*, p.resolution_id IS NOT NULL AS pending_review' + query +
                ' ORDER BY c.created_utc DESC,c.tracking_number LIMIT ? OFFSET ?', (*filters, limit, offset))
            return {'source': 'local_demo', 'total': total, 'pending_count': pending,
                    'analytics': complaint_analytics(db, datetime.now(timezone.utc).date()),
                    'records': [dict(row) for row in records]}

    def check_public_note(note):
        if store.staff_key in note or re.search(r'DEMO-[a-f0-9]{24}', note, re.I):
            raise HTTPException(422, 'Remove private codes and keys from the explanation.')

    def check_resolution(current, body):
        if current['version'] != body.expected_version or current['resolution_id'] != body.resolution_id:
            raise HTTPException(409, 'This complaint changed. Refresh the complaint and try again.')

    @app.post('/api/demo/review-requests')
    def request_review(body: ReviewRequest, request: Request):
        check_write(request)
        check_public_note(body.note)
        with store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            current = store.detail(db, body.tracking_number)
            # A lost response can be retried even after staff have acted on the request.
            previous = db.execute("""
                SELECT u.tracking_number, r.resolution_id, r.note FROM review_requests r
                JOIN updates u ON u.id=r.resolution_id WHERE r.retry_token=?""",
                (body.retry_token,)).fetchone()
            if previous:
                if tuple(previous) != (body.tracking_number, body.resolution_id, body.note):
                    raise HTTPException(409, 'Retry details changed. Check status again before submitting.')
                return current
            if any(r['resolution_id'] == body.resolution_id for r in current['review_history']):
                raise HTTPException(409, 'A request already exists for this resolution. Check status again.')
            check_resolution(current, body)
            if not current['can_request_review']:
                raise HTTPException(409, 'Only resolved Lahore waste reports can request review.')
            db.execute('INSERT INTO review_requests (resolution_id,retry_token,note,created_utc) VALUES (?,?,?,?)',
                       (body.resolution_id, body.retry_token, body.note, datetime.now(timezone.utc).isoformat()))
            db.execute('UPDATE complaints SET version=version+1 WHERE tracking_number=?', (body.tracking_number,))
            return store.detail(db, body.tracking_number)

    def change_status(db, current, status, note):
        number = current['tracking_number']
        now = datetime.now(timezone.utc).isoformat()
        if current['pending_review']:
            # The only allowed transition from Resolved is reopening.
            db.execute("INSERT INTO review_decisions (resolution_id,outcome,note,created_utc) VALUES (?, 'Reopened', ?, ?)",
                       (current['resolution_id'], note, now))
        db.execute('UPDATE complaints SET status=?,version=version+1 WHERE tracking_number=?', (status, number))
        db.execute('INSERT INTO updates (tracking_number,status,note,created_utc) VALUES (?,?,?,?)',
                   (number, status, note, now))

    @app.post('/api/demo/staff/review-decision')
    def decide(body: ReviewDecision, request: Request):
        check_write(request)
        check_staff(request)
        check_public_note(body.note)
        with store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            current = store.detail(db, body.tracking_number)
            check_resolution(current, body)
            if not current['pending_review']:
                raise HTTPException(409, 'This request is no longer pending. Refresh the queue.')
            if body.outcome == 'Reopened':
                change_status(db, current, 'In review', body.note)
            else:
                db.execute('INSERT INTO review_decisions (resolution_id,outcome,note,created_utc) VALUES (?,?,?,?)',
                           (body.resolution_id, body.outcome, body.note, datetime.now(timezone.utc).isoformat()))
                db.execute('UPDATE complaints SET version=version+1 WHERE tracking_number=?', (body.tracking_number,))
            return store.detail(db, body.tracking_number)

    @app.post('/api/demo/staff/assignment')
    def assign(body: Assignment, request: Request):
        check_write(request)
        check_staff(request)
        check_public_note(body.note)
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
        check_public_note(body.note)
        with store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            current = store.detail(db, body.tracking_number)
            if current['version'] != body.expected_version:
                raise HTTPException(409, 'This complaint changed. Reload the staff queue before updating.')
            if body.status not in TRANSITIONS[current['status']]:
                raise HTTPException(409, 'Invalid status transition. Reload the queue and choose an allowed next status.')
            change_status(db, current, body.status, body.note)
            return store.detail(db, body.tracking_number)
