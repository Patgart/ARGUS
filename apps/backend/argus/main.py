# SPDX-License-Identifier: AGPL-3.0-only
from argus.api import create_app
from argus.config import APISettings
from argus.service import Dependencies

app = create_app(APISettings(), Dependencies())
