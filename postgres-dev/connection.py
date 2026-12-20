"""Only the isolated Compose database is a valid target for these tools."""
from pathlib import Path

from sqlalchemy import URL, create_engine
from sqlalchemy.pool import NullPool


LOGINS = {"developer": "developer", "migrator": "resolveai_migrator", "app": "resolveai_app"}


def development_engine(account="developer"):
    username = LOGINS[account]
    password = Path(f"/{account}/password").read_text(encoding="ascii").strip()
    if not password:
        raise RuntimeError("Missing PostgreSQL development credential")
    url = URL.create(
        "postgresql+psycopg",
        username=username,
        password=password,
        host="db",
        port=5432,
        database="resolveai_dev",
    )
    return create_engine(url, poolclass=NullPool, connect_args={"connect_timeout": 5})
