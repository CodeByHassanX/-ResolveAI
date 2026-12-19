"""Only the isolated Compose database is a valid target for these tools."""
from pathlib import Path

from sqlalchemy import URL, create_engine
from sqlalchemy.pool import NullPool


def development_engine():
    password = Path("/developer/password").read_text(encoding="ascii").strip()
    if not password:
        raise RuntimeError("Missing PostgreSQL development credential")
    url = URL.create(
        "postgresql+psycopg",
        username="developer",
        password=password,
        host="db",
        port=5432,
        database="resolveai_dev",
    )
    return create_engine(url, poolclass=NullPool, connect_args={"connect_timeout": 5})
