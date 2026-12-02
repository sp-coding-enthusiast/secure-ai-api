
from app.authorization import (
    can_access_document,
    filter_authorized_documents,
)
from app.document_store import get_all_documents
from app.security import DemoUser
from app.document_store import Document
from app.security import DemoUser
from app.authorization import can_access_document
from app.document_store import get_authorized_documents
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


def test_hr_cannot_access_confidential_document_even_if_role_allowed():
    user = DemoUser(
        employee_id="EMP002",
        roles=("HR",),
    )

    document = Document(
        document_id="TEST-001",
        title="Confidential Test Report",
        content="Sensitive information",
        classification="Confidential",
        allowed_roles=("HR", "OilTrader"),
    )

    assert can_access_document(user, document) is False


def test_unknown_classification_is_denied():
    user = DemoUser(
        employee_id="EMP001",
        roles=("OilTrader",),
    )

    document = Document(
        document_id="TEST-002",
        title="Unknown Classification",
        content="Sensitive information",
        classification="TopSecret",
        allowed_roles=("OilTrader",),
    )

    assert can_access_document(user, document) is False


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

def test_oil_trader_gets_authorized_documents():
    user = DemoUser(
        employee_id="EMP001",
        roles=("OilTrader",),
    )

    documents = get_authorized_documents(user)

    document_ids = [
        document.document_id
        for document in documents
    ]

    assert "OIL-001" in document_ids
    assert "HR-001" in document_ids


def test_hr_cannot_get_confidential_oil_report():
    user = DemoUser(
        employee_id="EMP002",
        roles=("HR",),
    )

    documents = get_authorized_documents(user)

    document_ids = [
        document.document_id
        for document in documents
    ]

    assert "OIL-001" not in document_ids
    assert "HR-001" in document_ids

