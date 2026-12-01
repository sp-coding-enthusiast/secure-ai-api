
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.security import get_current_user


@pytest.fixture
def mock_settings(monkeypatch):
    settings = SimpleNamespace(
        oil_trader_demo_token="oil-trader-secret",
        hr_demo_token="hr-secret",
    )

    monkeypatch.setattr(
        "app.security.get_settings",
        lambda: settings,
    )


def test_oil_trader_token_returns_oil_trader_identity(mock_settings):
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="oil-trader-secret",
    )

    user = get_current_user(credentials)

    assert user.employee_id == "EMP001"
    assert user.roles == ("OilTrader",)


def test_hr_token_returns_hr_identity(mock_settings):
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="hr-secret",
    )

    user = get_current_user(credentials)

    assert user.employee_id == "EMP002"
    assert user.roles == ("HR",)


def test_invalid_token_is_rejected(mock_settings):
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid-token",
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials)

    assert exc.value.status_code == 401


def test_missing_credentials_are_rejected(mock_settings):
    with pytest.raises(HTTPException) as exc:
        get_current_user(None)

    assert exc.value.status_code == 401
