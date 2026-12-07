# SPDX-License-Identifier: AGPL-3.0-only
from typing import Any

from celery import signals

from argus.config import QueueSettings
from argus.jobs import create_celery
from argus.logs import configure_logging


def setup_logging(**_: Any) -> None:
    configure_logging()


# Connecting this handler stops Celery from installing its own text formatter.
signals.setup_logging.connect(setup_logging, weak=False)


celery = create_celery(QueueSettings())  # type: ignore[call-arg]
