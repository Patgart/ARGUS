# SPDX-License-Identifier: AGPL-3.0-only
from typing import Literal
from urllib.parse import quote

from pydantic import Field, SecretStr, TypeAdapter, model_validator
from pydantic.networks import HttpUrl, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ARGUS_", hide_input_in_errors=True)


class DatabaseSettings(Settings):
    db_host: str = "argus-db"
    db_port: int = Field(default=5432, gt=0, le=65535)
    db_user: str = "argus"
    db_name: str = "argus"
    db_password: SecretStr = Field(min_length=1)

    @property
    def url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


class QueueSettings(Settings):
    broker_host: str = "argus-broker"
    broker_port: int = Field(default=5672, gt=0, le=65535)
    broker_user: str = "argus"
    broker_password: SecretStr = Field(min_length=1)
    redis_url: RedisDsn = RedisDsn("redis://argus-redis:6379/0")

    @property
    def broker_url(self) -> str:
        user = quote(self.broker_user, safe="")
        password = quote(self.broker_password.get_secret_value(), safe="")
        return f"amqp://{user}:{password}@{self.broker_host}:{self.broker_port}/argus"


class APISettings(Settings):
    environment: Literal["development", "production", "test"] = "production"
    dev_auth_enabled: bool = False
    dev_token: SecretStr | None = None
    oidc_issuer: str = ""
    oidc_audience: str = ""
    oidc_jwks_url: str = ""
    # JSON lists of CIDR ranges, e.g. ARGUS_EGRESS_ALLOW_NETWORKS='["10.20.0.0/16"]'.
    egress_allow_networks: list[str] = []
    egress_deny_networks: list[str] = []
    readiness_cache_seconds: float = Field(default=5.0, ge=0, le=60)

    @model_validator(mode="after")
    def validate_auth(self) -> "APISettings":
        if self.dev_auth_enabled and (
            self.environment != "development"
            or self.dev_token is None
            or len(self.dev_token.get_secret_value()) < 32
        ):
            raise ValueError("Development authentication requires development mode and a token")
        from argus.egress import EgressPolicy

        try:
            EgressPolicy.from_strings(self.egress_allow_networks, self.egress_deny_networks)
        except ValueError as error:
            raise ValueError("Egress networks must be valid CIDR ranges") from error
        oidc_fields = (self.oidc_issuer, self.oidc_audience, self.oidc_jwks_url)
        if self.environment == "production" or any(oidc_fields):
            if not all(value.strip() for value in oidc_fields):
                raise ValueError("OIDC issuer, audience and JWKS URL are required")
            adapter = TypeAdapter(HttpUrl)
            for value in (self.oidc_issuer, self.oidc_jwks_url):
                url = adapter.validate_python(value)
                if url.scheme != "https" or url.username or url.password or url.fragment:
                    raise ValueError(
                        "OIDC endpoints require HTTPS and must omit userinfo/fragments"
                    )
        return self
