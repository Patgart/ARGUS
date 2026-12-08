# SPDX-License-Identifier: AGPL-3.0-only
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime
from time import perf_counter
from typing import Annotated, Any, Literal
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Query, Request, Response
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from starlette.middleware.base import RequestResponseEndpoint

from argus import VERSION
from argus.auth import Authenticator
from argus.config import APISettings
from argus.domain.inventory_view import MAX_PAGE, AssetView
from argus.service import CheckState, Dependencies, ReadinessCache

logger = logging.getLogger("argus.api")


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Readiness(BaseModel):
    status: Literal["ready", "degraded"]
    checks: dict[str, CheckState]


class Version(BaseModel):
    version: str = VERSION


class SystemStatus(BaseModel):
    version: str = VERSION
    readiness: Readiness
    scheduler_heartbeat: bool


class IntegrationType(BaseModel):
    id: str
    name: str


class InventoryIdentifier(BaseModel):
    kind: str
    namespace: str
    value: str
    strong: bool


class InventoryRecord(BaseModel):
    source_instance_id: UUID
    source_name: str
    source_kind: str
    source_record_id: str
    collection_run_id: UUID
    run_status: str
    run_completeness: str
    observation_id: UUID
    observed_at: datetime
    display_name: str
    data: dict[str, Any]


class InventoryAsset(BaseModel):
    id: UUID
    display_name: str
    kind: str
    created_at: datetime
    identifiers: list[InventoryIdentifier]
    records: list[InventoryRecord]

    @classmethod
    def of(cls, asset: AssetView) -> "InventoryAsset":
        return cls(
            id=asset.id,
            display_name=asset.display_name,
            kind=asset.kind,
            created_at=asset.created_at,
            identifiers=[InventoryIdentifier(**vars(item)) for item in asset.identifiers],
            records=[InventoryRecord(**vars(item)) for item in asset.records],
        )


class InventoryPage(BaseModel):
    items: list[InventoryAsset]
    next_after: UUID | None


def create_app(settings: APISettings, services: Dependencies) -> FastAPI:
    prefix = "/api/v1"
    authenticator = Authenticator(settings)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            services.close()

    app = FastAPI(
        title="ARGUS API",
        version=VERSION,
        docs_url=None,
        redoc_url=None,
        openapi_url=f"{prefix}/openapi.json",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def correlate(request: Request, call_next: RequestResponseEndpoint) -> Response:
        started = perf_counter()
        request_id = str(uuid4())
        if value := request.headers.get("x-request-id"):
            try:
                request_id = str(UUID(value))
            except ValueError:
                pass
        try:
            response = await call_next(request)
        except Exception as error:
            logger.error(
                "request_error",
                extra={"fields": {"request_id": request_id, "error_type": type(error).__name__}},
            )
            response = JSONResponse(
                {"detail": "Internal server error", "request_id": request_id}, status_code=500
            )
        response.headers["X-Request-ID"] = request_id
        response.headers["Cache-Control"] = "no-store"
        route = request.scope.get("route")
        principal = getattr(request.state, "principal", None)
        logger.info(
            "http_request",
            extra={
                "fields": {
                    "request_id": request_id,
                    "method": request.method,
                    # The route template, never the raw path, so identifiers stay out of logs.
                    "route": getattr(route, "path", None),
                    "status": response.status_code,
                    "duration_ms": round((perf_counter() - started) * 1000, 1),
                    "principal": getattr(principal, "subject", None),
                }
            },
        )
        return response

    readiness_cache = ReadinessCache(services.readiness, settings.readiness_cache_seconds)

    def get_readiness() -> Readiness:
        checks = readiness_cache.get()
        return Readiness(
            status="ready" if all(state == "ok" for state in checks.values()) else "degraded",
            checks=checks,
        )

    @app.get(f"{prefix}/docs", include_in_schema=False)
    def docs() -> HTMLResponse:
        return get_swagger_ui_html(
            openapi_url=f"{prefix}/openapi.json",
            title="ARGUS API",
            swagger_js_url="/docs-assets/swagger-ui-bundle.js",
            swagger_css_url="/docs-assets/swagger-ui.css",
            swagger_favicon_url="data:,",
        )

    @app.get(f"{prefix}/health")
    def health() -> Health:
        return Health()

    @app.get(f"{prefix}/ready", responses={503: {"model": Readiness}})
    def ready(response: Response) -> Readiness:
        readiness = get_readiness()
        if readiness.status == "degraded":
            response.status_code = 503
        return readiness

    @app.get(f"{prefix}/version")
    def version() -> Version:
        return Version()

    @app.get(
        f"{prefix}/system/status", dependencies=[Depends(authenticator.require("argus.admin"))]
    )
    def status() -> SystemStatus:
        return SystemStatus(readiness=get_readiness(), scheduler_heartbeat=services.scheduler())

    # The inventory shows source data, so it needs the administrator role until a separate
    # reader role is decided (ARGUS-005).
    @app.get(
        f"{prefix}/inventory/assets", dependencies=[Depends(authenticator.require("argus.admin"))]
    )
    def inventory(
        limit: Annotated[int, Query(ge=1, le=MAX_PAGE)] = 50, after: UUID | None = None
    ) -> InventoryPage:
        assets = services.inventory(limit, after)
        return InventoryPage(
            items=[InventoryAsset.of(asset) for asset in assets],
            next_after=assets[-1].id if len(assets) == limit else None,
        )

    @app.get(f"{prefix}/integrations/types")
    def integrations() -> list[IntegrationType]:
        return []

    return app
