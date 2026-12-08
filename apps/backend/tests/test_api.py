# SPDX-License-Identifier: AGPL-3.0-only
import base64
import hashlib
import hmac
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock
from uuid import UUID, uuid4

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from argus.api import create_app
from argus.config import APISettings
from argus.domain.inventory_view import AssetView, IdentifierView
from argus.egress import Destination, EgressPolicy, resolve_destination
from argus.service import Dependencies, ReadinessCache

DEV_TOKEN = "synthetic-dev-token-for-unit-tests-only"  # noqa: S105
BASE = "/api/v1"


def synthetic_destination(address: str):  # type: ignore[no-untyped-def]
    """Resolve every host to ``address`` instead of using DNS."""

    def resolve(url: str, policy: EgressPolicy) -> Destination:
        return resolve_destination(url, policy, lambda host, port: [address])

    return resolve


@pytest.fixture(autouse=True)
def public_dns(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("argus.auth.resolve_destination", synthetic_destination("8.8.8.8"))


@pytest.fixture
def services() -> Mock:
    mock = Mock(spec=Dependencies)
    mock.readiness.return_value = {"database": "ok", "broker": "ok", "cache": "ok"}
    mock.scheduler.return_value = True
    return mock


def test_public_api_and_correlation(services: Mock) -> None:
    with TestClient(create_app(APISettings(environment="test"), services)) as client:
        correlation = str(uuid4())
        health = client.get(f"{BASE}/health", headers={"X-Request-ID": correlation})
        assert health.json() == {"status": "ok"}
        assert health.headers["X-Request-ID"] == correlation
        assert health.headers["Cache-Control"] == "no-store"
        assert client.get(f"{BASE}/ready").json()["status"] == "ready"
        assert client.get(f"{BASE}/version").json() == {"version": "0.1.0"}
        assert client.get(f"{BASE}/integrations/types").json() == []
        assert client.get(f"{BASE}/docs").status_code == 200
        assert "/docs-assets/swagger-ui-bundle.js" in client.get(f"{BASE}/docs").text
        assert f"{BASE}/ready" in client.get(f"{BASE}/openapi.json").json()["paths"]
    services.close.assert_called_once()


def test_degraded_readiness_is_503(services: Mock) -> None:
    services.readiness.return_value["database"] = "unavailable"
    with TestClient(create_app(APISettings(environment="test"), services)) as client:
        response = client.get(f"{BASE}/ready")
    assert response.status_code == 503
    assert response.json()["checks"]["database"] == "unavailable"


def test_unexpected_error_is_sanitised(services: Mock) -> None:
    services.readiness.side_effect = RuntimeError("internal detail")
    with TestClient(create_app(APISettings(environment="test"), services)) as client:
        response = client.get(f"{BASE}/ready", headers={"X-Request-ID": "invalid"})
    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error"
    assert str(UUID(response.headers["X-Request-ID"])) == response.json()["request_id"]
    assert "internal detail" not in response.text


def test_system_status_requires_explicit_development_authentication(services: Mock) -> None:
    settings = APISettings(environment="development", dev_auth_enabled=True, dev_token=DEV_TOKEN)
    with TestClient(create_app(settings, services)) as client:
        assert client.get(f"{BASE}/system/status").status_code == 401
        path = f"{BASE}/system/status"
        assert client.get(path, headers={"Authorization": "Bearer invalid"}).status_code == 401
        response = client.get(path, headers={"Authorization": f"Bearer {DEV_TOKEN}"})
    assert response.status_code == 200
    assert response.json()["scheduler_heartbeat"] is True


def test_production_does_not_accept_development_token(services: Mock) -> None:
    settings = APISettings(
        environment="production",
        dev_token=DEV_TOKEN,
        oidc_issuer="https://issuer.example.test",
        oidc_jwks_url="https://issuer.example.test/jwks",
        oidc_audience="argus-api",
    )
    with TestClient(create_app(settings, services)) as client:
        response = client.get(
            f"{BASE}/system/status", headers={"Authorization": f"Bearer {DEV_TOKEN}"}
        )
    assert response.status_code == 401


def test_oidc_validates_signature_audience_and_roles(
    services: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    issuer = "https://issuer.example.test"
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private_key.public_key()))
    public_jwk["kid"] = "synthetic-signing-key"
    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", lambda _: {"keys": [public_jwk]})
    settings = APISettings(
        environment="production",
        oidc_issuer=issuer,
        oidc_jwks_url=f"{issuer}/jwks",
        oidc_audience="argus-api",
    )

    def credentials(audience: str, roles: list[str]) -> dict[str, str]:
        token = jwt.encode(
            {
                "iss": issuer,
                "sub": "synthetic-user",
                "aud": audience,
                "exp": datetime.now(UTC) + timedelta(minutes=5),
                "roles": roles,
            },
            private_key,
            algorithm="RS256",
            headers={"kid": public_jwk["kid"]},
        )
        return {"Authorization": f"Bearer {token}"}

    with TestClient(create_app(settings, services)) as client:
        path = f"{BASE}/system/status"
        allowed = credentials("argus-api", ["argus.admin"])
        wrong_audience = credentials("other-api", ["argus.admin"])
        assert client.get(path, headers=allowed).status_code == 200
        assert client.get(path, headers=credentials("argus-api", [])).status_code == 403
        assert client.get(path, headers=wrong_audience).status_code == 401
        services.inventory.return_value = []
        inventory = f"{BASE}/inventory/assets"
        assert client.get(inventory, headers=allowed).status_code == 200
        reader = credentials("argus-api", ["argus.viewer"])
        assert client.get(inventory, headers=reader).status_code == 403


def test_readiness_probes_are_coalesced_and_cached(services: Mock) -> None:
    calls = 0
    release = threading.Event()

    def slow_probe() -> dict[str, str]:
        nonlocal calls
        calls += 1
        release.wait(2)
        return {"database": "ok", "schema": "ok", "broker": "ok", "cache": "ok"}

    services.readiness.side_effect = slow_probe
    settings = APISettings(environment="test", readiness_cache_seconds=30)
    with TestClient(create_app(settings, services)) as client:
        with ThreadPoolExecutor(max_workers=20) as pool:
            futures = [pool.submit(client.get, f"{BASE}/ready") for _ in range(20)]
            release.set()
            statuses = {future.result().status_code for future in futures}
        assert client.get(f"{BASE}/ready").status_code == 200
    assert statuses == {200}
    assert calls == 1


def test_readiness_cache_expires() -> None:
    now = [0.0]
    probe = Mock(return_value={"database": "ok"})
    cache = ReadinessCache(probe, ttl=5, clock=lambda: now[0])
    cache.get()
    now[0] = 4.9
    cache.get()
    assert probe.call_count == 1
    now[0] = 5.0
    cache.get()
    assert probe.call_count == 2


ISSUER = "https://issuer.example.test"


@pytest.fixture
def oidc(monkeypatch: pytest.MonkeyPatch) -> tuple[APISettings, rsa.RSAPrivateKey, dict[str, str]]:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private_key.public_key()))
    public_jwk["kid"] = "synthetic-signing-key"
    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", lambda _: {"keys": [public_jwk]})
    settings = APISettings(
        environment="production",
        oidc_issuer=ISSUER,
        oidc_jwks_url=f"{ISSUER}/jwks",
        oidc_audience="argus-api",
    )
    return settings, private_key, public_jwk


def claims(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "iss": ISSUER,
        "sub": "synthetic-user",
        "aud": "argus-api",
        "exp": datetime.now(UTC) + timedelta(minutes=5),
        "roles": ["argus.admin"],
    }
    base.update(overrides)
    return base


def test_invalid_tokens_are_rejected(
    services: Mock, oidc: tuple[APISettings, rsa.RSAPrivateKey, dict[str, str]]
) -> None:
    settings, key, jwk = oidc
    kid = {"kid": jwk["kid"]}
    public_pem = key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    tokens = {
        "expired": jwt.encode(
            claims(exp=datetime.now(UTC) - timedelta(minutes=1)), key, "RS256", headers=kid
        ),
        "wrong issuer": jwt.encode(
            claims(iss="https://attacker.example.test"), key, "RS256", headers=kid
        ),
        "missing subject": jwt.encode(
            {k: v for k, v in claims().items() if k != "sub"}, key, "RS256", headers=kid
        ),
        "unsigned": jwt.encode(claims(), None, "none", headers=kid),
        "hs256 with public key": hmac_token(claims(), public_pem, kid),
        "foreign signature": jwt.encode(claims(), other_key, "RS256", headers=kid),
        "unknown kid": jwt.encode(claims(), key, "RS256", headers={"kid": "unknown"}),
        "malformed": "not-a-jwt",
    }
    with TestClient(create_app(settings, services)) as client:
        for name, token in tokens.items():
            response = client.get(
                f"{BASE}/system/status", headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 401, name


def hmac_token(payload: dict[str, object], secret: bytes, headers: dict[str, str]) -> str:
    """Build an HS256 token signed with the RSA public key (algorithm confusion attempt)."""
    segments = [
        base64url(json.dumps({"alg": "HS256", "typ": "JWT", **headers}).encode()),
        base64url(json.dumps(payload, default=lambda value: int(value.timestamp())).encode()),
    ]
    signature = hmac.new(secret, ".".join(segments).encode(), hashlib.sha256).digest()
    return ".".join([*segments, base64url(signature)])


def base64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def test_non_list_roles_grant_nothing(
    services: Mock, oidc: tuple[APISettings, rsa.RSAPrivateKey, dict[str, str]]
) -> None:
    settings, key, jwk = oidc
    token = jwt.encode(claims(roles="argus.admin"), key, "RS256", headers={"kid": jwk["kid"]})
    with TestClient(create_app(settings, services)) as client:
        response = client.get(f"{BASE}/system/status", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_identity_provider_outage_is_503(services: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    def unreachable(_: object) -> None:
        raise jwt.PyJWKClientConnectionError("synthetic outage")

    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", unreachable)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    settings = APISettings(
        environment="production",
        oidc_issuer=ISSUER,
        oidc_jwks_url=f"{ISSUER}/jwks",
        oidc_audience="argus-api",
    )
    token = jwt.encode(claims(), key, "RS256", headers={"kid": "any"})
    with TestClient(create_app(settings, services)) as client:
        response = client.get(f"{BASE}/system/status", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 503
    assert response.headers["Retry-After"] == "30"


def test_jwks_fetch_obeys_egress_policy(services: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    fetched: list[str] = []
    monkeypatch.setattr("argus.auth.resolve_destination", synthetic_destination("10.0.0.7"))
    monkeypatch.setattr(
        jwt.PyJWKClient, "fetch_data", lambda self: fetched.append(self.uri) or {"keys": []}
    )
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    token = jwt.encode(claims(), key, "RS256", headers={"kid": "any"})
    for allow, expected in (([], 503), (["10.0.0.0/24"], 401)):
        settings = APISettings(
            environment="production",
            oidc_issuer=ISSUER,
            oidc_jwks_url=f"{ISSUER}/jwks",
            oidc_audience="argus-api",
            egress_allow_networks=allow,
        )
        with TestClient(create_app(settings, services)) as client:
            response = client.get(
                f"{BASE}/system/status", headers={"Authorization": f"Bearer {token}"}
            )
        assert response.status_code == expected
    assert fetched  # the allowed configuration reached the (stubbed) network fetch


def test_inventory_requires_the_admin_role_and_pages(services: Mock) -> None:
    asset = AssetView(
        id=UUID("00000000-0000-4000-8000-000000000001"),
        display_name="fixture host",
        kind="unknown",
        created_at=datetime(2026, 12, 8, tzinfo=UTC),
        identifiers=(IdentifierView("serial_number", "vendor", "fixture-serial", True),),
        records=(),
    )
    services.inventory.return_value = [asset]
    settings = APISettings(environment="development", dev_auth_enabled=True, dev_token=DEV_TOKEN)
    path = f"{BASE}/inventory/assets"
    auth = {"Authorization": f"Bearer {DEV_TOKEN}"}
    with TestClient(create_app(settings, services)) as client:
        assert client.get(path).status_code == 401
        assert client.get(path, params={"limit": 0}, headers=auth).status_code == 422
        assert client.get(path, params={"limit": 201}, headers=auth).status_code == 422
        full = client.get(path, params={"limit": 1}, headers=auth).json()
        services.inventory.assert_called_with(1, None)
        last = client.get(path, params={"after": str(asset.id)}, headers=auth).json()
        services.inventory.assert_called_with(50, asset.id)
    assert full["next_after"] == str(asset.id)
    assert full["items"][0]["identifiers"][0]["value"] == "fixture-serial"
    assert last["next_after"] is None
