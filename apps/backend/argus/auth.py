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


@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str]


Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]


def require_role(settings: APISettings, role: str) -> Callable[..., Principal]:
    keys = (
        jwt.PyJWKClient(settings.oidc_jwks_url, lifespan=300, timeout=3)
        if settings.oidc_jwks_url
        else None
    )

    def authorize(credentials: Credentials) -> Principal:
        unauthorized = HTTPException(
            status_code=401,
            detail="Valid bearer credentials required",
            headers={"WWW-Authenticate": "Bearer"},
        )
        if credentials is None:
            raise unauthorized
        token = credentials.credentials
        if (
            settings.environment == "development"
            and settings.dev_auth_enabled
            and settings.dev_token is not None
            and compare_digest(token.encode(), settings.dev_token.get_secret_value().encode())
        ):
            principal = Principal("local-developer", frozenset({"argus.admin"}))
        elif keys is not None:
            try:
                signing_key = keys.get_signing_key_from_jwt(token)
                claims = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=["RS256"],
                    audience=settings.oidc_audience,
                    issuer=settings.oidc_issuer,
                    options={"require": ["iss", "aud", "exp", "sub"]},
                )
            except jwt.PyJWTError:
                raise unauthorized from None
            roles = claims.get("roles")
            principal = Principal(
                claims["sub"],
                frozenset(item for item in roles if isinstance(item, str))
                if isinstance(roles, list)
                else frozenset(),
            )
        else:
            raise unauthorized
        if role not in principal.roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return principal

    return authorize
