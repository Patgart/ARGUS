# SPDX-License-Identifier: AGPL-3.0-only
from celery import Celery
from redis import Redis

from argus.config import QueueSettings

HEARTBEAT_KEY = "argus:beat:heartbeat"


def create_cache(settings: QueueSettings) -> Redis:
    return Redis.from_url(
        str(settings.redis_url), socket_connect_timeout=1, socket_timeout=1, decode_responses=True
    )


def create_celery(settings: QueueSettings) -> Celery:
    application = Celery("argus", broker=settings.broker_url, backend="rpc://")
    application.conf.update(
        accept_content=["json"],
        task_serializer="json",
        result_serializer="json",
        broker_connection_retry_on_startup=True,
        broker_connection_timeout=2,
        task_publish_retry=False,
        result_expires=60,
        beat_schedule={
            "scheduler-heartbeat": {"task": "argus.scheduler.heartbeat", "schedule": 15.0}
        },
    )
    application.task(name="argus.system.echo")(echo)

    def heartbeat() -> None:
        with create_cache(settings) as cache:
            cache.set(HEARTBEAT_KEY, "ok", ex=45)

    application.task(name="argus.scheduler.heartbeat", ignore_result=True)(heartbeat)
    return application


def echo(marker: str) -> str:
    return marker
