# SPDX-License-Identifier: AGPL-3.0-only
from argus.api import create_app
from argus.config import APISettings
from argus.logs import configure_logging
from argus.service import Dependencies

configure_logging()
app = create_app(APISettings(), Dependencies())
