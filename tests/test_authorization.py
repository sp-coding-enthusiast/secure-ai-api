
from app.authorization import (
    can_access_document,
    filter_authorized_documents,
)
from app.document_store import get_all_documents
from app.security import DemoUser


def test_oil_trader_can_access_confidential_oil_report():
    user = DemoUser(
        employee_id="EMP001",
        roles=("OilTrader",),
    )

    documents = get_all_documents()

    result = filter_authorized_documents(user, documents)

    document_ids = [doc.document_id for doc in result]

    assert "OIL-001" in document_ids


def test_hr_cannot_access_confidential_oil_report():
    user = DemoUser(
        employee_id="EMP002",
        roles=("HR",),
    )

    documents = get_all_documents()

    result = filter_authorized_documents(user, documents)

    document_ids = [doc.document_id for doc in result]

    assert "OIL-001" not in document_ids


def test_hr_can_access_internal_hr_document():
    user = DemoUser(
        employee_id="EMP002",
        roles=("HR",),
    )

    documents = get_all_documents()

    result = filter_authorized_documents(user, documents)

    document_ids = [doc.document_id for doc in result]

    assert "HR-001" in document_ids


def test_user_without_roles_cannot_access_documents():
    user = DemoUser(
        employee_id="EMP003",
        roles=(),
    )

    documents = get_all_documents()

    result = filter_authorized_documents(user, documents)

    assert result == []


def test_document_access_is_denied_for_non_matching_role():
    user = DemoUser(
        employee_id="EMP002",
        roles=("HR",),
    )

    oil_report = get_all_documents()[0]

    assert can_access_document(user, oil_report) is False
