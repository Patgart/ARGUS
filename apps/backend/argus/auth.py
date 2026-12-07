# SPDX-License-Identifier: AGPL-3.0-only
from collections.abc import Callable
from dataclasses import dataclass
from secrets import compare_digest
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from argus.config import APISettings

bearer = HTTPBearer(auto_error=False)
JWKS_RETRY_AFTER_SECONDS = 30


@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str]


Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]


class Authenticator:
    """Validates bearer credentials for one application instance.

    A single JWKS client is shared by every protected route so keys are cached once.
    An unreachable identity provider yields 503 rather than 401, so clients retry instead of
    discarding valid tokens.
    """

    def __init__(self, settings: APISettings) -> None:
        self.settings = settings
        self.keys = (
            jwt.PyJWKClient(settings.oidc_jwks_url, lifespan=300, timeout=3)
            if settings.oidc_jwks_url
            else None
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
        def authorize(credentials: Credentials) -> Principal:
            if credentials is None:
                raise HTTPException(
                    status_code=401,
                    detail="Valid bearer credentials required",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            principal = self.authenticate(credentials.credentials)
            if role not in principal.roles:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            return principal

        return authorize
