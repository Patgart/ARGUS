# SPDX-License-Identifier: AGPL-3.0-only
from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from argus.config import DatabaseSettings


def run_migrations() -> None:
    if context.is_offline_mode():
        context.configure(dialect_name="postgresql", literal_binds=True)
        with context.begin_transaction():
            context.run_migrations()
        return

    settings = DatabaseSettings()  # type: ignore[call-arg]
    engine = create_engine(settings.url, poolclass=NullPool, connect_args={"connect_timeout": 5})
    with engine.connect() as connection:
        context.configure(connection=connection)
        with context.begin_transaction():
            context.run_migrations()


run_migrations()
