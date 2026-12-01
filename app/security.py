
import secrets
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class DemoUser:
    employee_id: str
    roles: tuple[str, ...]


def unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing or invalid bearer token",
        headers={"WWW-Authenticate": "Bearer"},
    )


def require_demo_token(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> None:
    """Existing shared-token authentication for current endpoints."""

    if credentials is None:
        raise unauthorized()

    expected = get_settings().demo_api_token

    if not secrets.compare_digest(credentials.credentials, expected):
        raise unauthorized()


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> DemoUser:
    """Resolve a demo employee identity from their bearer token."""

    if credentials is None:
        raise unauthorized()

    settings = get_settings()
    supplied_token = credentials.credentials

    if secrets.compare_digest(
        supplied_token,
        settings.oil_trader_demo_token,
    ):
        return DemoUser(
            employee_id="EMP001",
            roles=("OilTrader",),
        )

    if secrets.compare_digest(
        supplied_token,
        settings.hr_demo_token,
    ):
        return DemoUser(
            employee_id="EMP002",
            roles=("HR",),
        )

    raise unauthorized()
