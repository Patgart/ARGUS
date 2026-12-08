# SPDX-License-Identifier: AGPL-3.0-only
from time import monotonic, sleep
from uuid import uuid4

from argus.config import QueueSettings
from argus.jobs import HEARTBEAT_KEY, create_cache, create_celery


def main() -> None:
    queues = QueueSettings()  # type: ignore[call-arg]
    celery = create_celery(queues)
    marker = str(uuid4())
    result = celery.send_task("argus.system.echo", args=[marker])
    if result.get(timeout=15) != marker:
        raise SystemExit("Unexpected worker response")
    print("RabbitMQ publish, worker execution and RPC result verified.")
    deadline = monotonic() + 40
    with create_cache(queues) as cache:
        while not cache.exists(HEARTBEAT_KEY):
            if monotonic() > deadline:
                raise SystemExit("Scheduled heartbeat did not reach Redis")
            sleep(1)
    print("Celery Beat heartbeat received in Redis.")


if __name__ == "__main__":
    main()
