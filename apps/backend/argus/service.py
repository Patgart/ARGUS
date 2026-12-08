# SPDX-License-Identifier: AGPL-3.0-only
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from time import monotonic
from typing import Literal
from uuid import UUID

from kombu.exceptions import OperationalError
from redis.exceptions import RedisError
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from argus.config import DatabaseSettings, QueueSettings
from argus.domain.inventory_view import AssetView, list_assets
from argus.jobs import HEARTBEAT_KEY, create_cache, create_celery
from argus.schema import expected_heads

CheckState = Literal["ok", "unavailable"]


class SchemaMismatchError(Exception):
    """The database is not at the schema revision shipped with this build."""


class Dependencies:
    def __init__(self) -> None:
        settings = DatabaseSettings()  # type: ignore[call-arg]
        self.engine = create_engine(
            settings.url,
            connect_args={"connect_timeout": 2, "options": "-c statement_timeout=1500"},
            pool_pre_ping=True,
            pool_size=4,
            max_overflow=0,
            pool_timeout=2,
        )
        queues = QueueSettings()  # type: ignore[call-arg]
        self.celery = create_celery(queues)
        self.redis = create_cache(queues)

    def database(self) -> None:
        with self.engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    def schema(self) -> None:
        with self.engine.connect() as connection:
            current = frozenset(
                connection.execute(text("SELECT version_num FROM alembic_version")).scalars()
            )
        if current != expected_heads():
            raise SchemaMismatchError

    def inventory(self, limit: int, after: UUID | None) -> list[AssetView]:
        with self.engine.connect() as connection:
            return list_assets(connection, limit=limit, after=after)

    def broker(self) -> None:
        with self.celery.connection_for_read() as connection:
            connection.ensure_connection(max_retries=0, timeout=2)

    def cache(self) -> None:
        self.redis.ping()

    def readiness(self) -> dict[str, CheckState]:
        checks = {
            "database": self.database,
            "schema": self.schema,
            "broker": self.broker,
            "cache": self.cache,
        }
        with ThreadPoolExecutor(max_workers=len(checks)) as executor:
            return dict(zip(checks, executor.map(run_check, checks.values()), strict=True))

    def scheduler(self) -> bool:
        try:
            return bool(self.redis.exists(HEARTBEAT_KEY))
        except RedisError:
            return False

    def close(self) -> None:
        self.engine.dispose()
        self.redis.close()


class ReadinessCache:
    """Coalesce readiness probes so public requests cannot multiply dependency connections.

    Concurrent callers wait for the probe in flight; results are reused for ``ttl`` seconds.
    """

    def __init__(
        self,
        probe: Callable[[], dict[str, CheckState]],
        ttl: float,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self._probe = probe
        self._ttl = ttl
        self._clock = clock
        self._lock = Lock()
        self._value: dict[str, CheckState] | None = None
        self._checked = 0.0

    def get(self) -> dict[str, CheckState]:
        with self._lock:
            if self._value is None or self._clock() - self._checked >= self._ttl:
                self._value = self._probe()
                self._checked = self._clock()
            return dict(self._value)


def run_check(check: Callable[[], None]) -> CheckState:
    try:
        check()
    except (SQLAlchemyError, OperationalError, RedisError, OSError, SchemaMismatchError):
        return "unavailable"
    return "ok"
