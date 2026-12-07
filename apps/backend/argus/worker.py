# SPDX-License-Identifier: AGPL-3.0-only
from argus.config import QueueSettings
from argus.jobs import create_celery

celery = create_celery(QueueSettings())  # type: ignore[call-arg]
