# SPDX-License-Identifier: AGPL-3.0-only
import logging
from collections.abc import Callable
from dataclasses import dataclass
from secrets import compare_digest
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from argus.config import APISettings
from argus.egress import EgressDeniedError, EgressPolicy, resolve_destination

bearer = HTTPBearer(auto_error=False)
logger = logging.getLogger("argus.security")
JWKS_RETRY_AFTER_SECONDS = 30


@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str]


Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]


class GuardedJWKClient(jwt.PyJWKClient):
    """JWKS client that checks the outbound policy before every key fetch.

    PyJWT already refuses redirects. urllib resolves the host again after the check, so a DNS
    rebinding window remains; network-level egress restrictions close it (ADR 0003).
    """

    def __init__(self, uri: str, policy: EgressPolicy) -> None:
        super().__init__(uri, lifespan=300, timeout=3)
        self.policy = policy

    def fetch_data(self) -> object:
        try:
            resolve_destination(self.uri, self.policy)
        except EgressDeniedError as error:
            raise jwt.PyJWKClientConnectionError(f"JWKS endpoint refused: {error}") from None
        return super().fetch_data()


class Authenticator:
    """Validates bearer credentials for one application instance.

    A single JWKS client is shared by every protected route so keys are cached once.
    An unreachable identity provider yields 503 rather than 401, so clients retry instead of
    discarding valid tokens.
    """

    def __init__(self, settings: APISettings) -> None:
        self.settings = settings
        policy = EgressPolicy.from_strings(
            settings.egress_allow_networks, settings.egress_deny_networks
        )
        self.keys = (
            GuardedJWKClient(settings.oidc_jwks_url, policy) if settings.oidc_jwks_url else None
        )

    def authenticate(self, token: str) -> Principal:
        settings = self.settings
        unauthorized = HTTPException(
            status_code=401,
            detail="Valid bearer credentials required",
            headers={"WWW-Authenticate": "Bearer"},
        )
        if (
            settings.environment == "development"
            and settings.dev_auth_enabled
            and settings.dev_token is not None
            and compare_digest(token.encode(), settings.dev_token.get_secret_value().encode())
        ):
            return Principal("local-developer", frozenset({"argus.admin"}))
        if self.keys is None:
            raise unauthorized
        try:
            signing_key = self.keys.get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=settings.oidc_audience,
                issuer=settings.oidc_issuer,
                options={"require": ["iss", "aud", "exp", "sub"]},
            )
        except jwt.PyJWKClientConnectionError:
            raise HTTPException(
                status_code=503,
                detail="Identity provider keys are temporarily unavailable",
                headers={"Retry-After": str(JWKS_RETRY_AFTER_SECONDS)},
            ) from None
        except jwt.PyJWTError:
            raise unauthorized from None
        roles = claims.get("roles")
        return Principal(
            str(claims["sub"]),
            frozenset(item for item in roles if isinstance(item, str))
            if isinstance(roles, list)
            else frozenset(),
        )

    def require(self, role: str) -> Callable[..., Principal]:
        def authorize(request: Request, credentials: Credentials) -> Principal:
            if credentials is None:
                raise HTTPException(
                    status_code=401,
                    detail="Valid bearer credentials required",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            try:
                principal = self.authenticate(credentials.credentials)
            except HTTPException as error:
                logger.warning(
                    "authentication_failed", extra={"fields": {"status": error.status_code}}
                )
                raise
            request.state.principal = principal
            if role not in principal.roles:
                logger.warning(
                    "authorization_denied",
                    extra={"fields": {"principal": principal.subject, "required_role": role}},
                )
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            return principal

        return authorize
