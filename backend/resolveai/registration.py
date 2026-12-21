"""Optional PostgreSQL resident signup. Guest requests never use this connection."""

import hmac
import json
import threading
import time
from collections import deque
from pathlib import Path

import psycopg
from argon2 import PasswordHasher, Type
from argon2.exceptions import HashingError
from email_validator import validate_email
from fastapi import HTTPException, Request
from starlette.concurrency import run_in_threadpool

from resolveai.origin import check_origin

HASHER = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=1, type=Type.ID)
SECRET = Path("/run/resolveai-app/password")
MAX_BODY = 4096


def save_resident(email, encoded):
    with psycopg.connect(
        dbname="resolveai_dev",
        host="db",
        user="resolveai_app",
        password=SECRET.read_text(encoding="ascii").strip(),
        connect_timeout=3,
        options="-c statement_timeout=5000",
    ) as db:
        db.execute("SELECT portal.register_resident(%s, %s)", (email, encoded))


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError
    return fields


def credentials(raw):
    # FastAPI's default validation errors can echo the rejected input.
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
        if not isinstance(data, dict) or data.keys() != {"email", "password"}:
            raise ValueError
        email, password = data["email"], data["password"]
        if not isinstance(email, str) or not isinstance(password, str):
            raise TypeError
        if not 15 <= len(password) <= 128 or not password.strip():
            raise ValueError
        password.encode("utf-8")
        address = validate_email(
            email.strip(), allow_smtputf8=False, check_deliverability=False
        )
        return address.ascii_email.lower(), password
    except (TypeError, ValueError, RecursionError):
        raise HTTPException(422, "Check the email and password.") from None


def register(raw):
    email, password = credentials(raw)
    try:
        save_resident(email, HASHER.hash(password))
    except (psycopg.Error, OSError, UnicodeDecodeError, HashingError):
        raise HTTPException(503, "Registration is unavailable.") from None


def install_registration(app, token):
    # One local worker. Bound both signup attempts and concurrent Argon2 memory use.
    attempts = deque()
    slots = threading.BoundedSemaphore(2)
    lock = threading.Lock()

    @app.post("/api/auth/register", status_code=202)
    async def signup(request: Request):
        check_origin(request)
        if not hmac.compare_digest(
            request.headers.get("x-review-token", "").encode(), token.encode()
        ):
            raise HTTPException(403, "Invalid local session.")
        if (
            request.headers.get("content-type", "").split(";")[0].strip().lower()
            != "application/json"
        ):
            raise HTTPException(415, "JSON required.")
        with lock:
            now = time.monotonic()
            while attempts and attempts[0] <= now - 60:
                attempts.popleft()
            if len(attempts) >= 10:
                raise HTTPException(429, "Please try again later.")
            attempts.append(now)
        body = bytearray()
        async for chunk in request.stream():
            if len(chunk) + len(body) > MAX_BODY:
                raise HTTPException(413, "Request too large.")
            body.extend(chunk)
        if not slots.acquire(blocking=False):
            raise HTTPException(429, "Please try again later.")
        try:
            await run_in_threadpool(register, body)
        finally:
            slots.release()
        return {"status": "accepted"}
