# SPDX-License-Identifier: AGPL-3.0-only
import pytest
from pydantic import SecretStr, ValidationError

from argus.config import APISettings, DatabaseSettings, QueueSettings
from argus.jobs import create_celery


def test_production_requires_oidc() -> None:
    with pytest.raises(ValidationError, match="OIDC"):
        APISettings(environment="production")


def test_development_auth_rejected_in_other_environments() -> None:
    with pytest.raises(ValidationError, match="Development authentication"):
        APISettings(environment="production", dev_auth_enabled=True, dev_token=SecretStr("x" * 40))


def test_oidc_credentials_must_be_https() -> None:
    with pytest.raises(ValidationError, match="require HTTPS"):
        APISettings(
            environment="production",
            oidc_issuer="http://issuer.example.test",
            oidc_jwks_url="https://issuer.example.test/keys",
            oidc_audience="argus-api",
        )


def test_dsn_encodes_credentials_and_configures_job() -> None:
    secret = SecretStr("fake:/password")
    database = DatabaseSettings(db_password=secret)
    assert database.url.password == secret.get_secret_value()
    queue = QueueSettings(broker_password=secret)
    assert "fake%3A%2Fpassword" in queue.broker_url
    assert create_celery(queue).tasks["argus.system.echo"].run("synthetic") == "synthetic"


def test_egress_networks_must_be_cidr() -> None:
    with pytest.raises(ValidationError, match="CIDR"):
        APISettings(environment="test", egress_allow_networks=["not-a-network"])
    assert APISettings(environment="test", egress_allow_networks=["10.0.0.0/8"])
