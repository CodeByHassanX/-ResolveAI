"""Alembic environment for the separate PostgreSQL project only."""
from alembic import context

from connection import development_engine
from models import Base


def include_name(name, type_, parent_names):
    return type_ != "schema" or name == "portal"


if context.is_offline_mode():
    context.configure(dialect_name="postgresql", literal_binds=True, target_metadata=Base.metadata,
                      version_table_schema="portal")
    with context.begin_transaction():
        context.run_migrations()
else:
    with development_engine("migrator", for_alembic=True).connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata, include_schemas=True,
                          include_name=include_name, version_table_schema="portal")
        with context.begin_transaction():
            context.run_migrations()
