
from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    document_id: str
    title: str
    content: str
    classification: str
    allowed_roles: tuple[str, ...]


# In-memory documents for our security demonstration.
DOCUMENTS = [
    Document(
        document_id="OIL-001",
        title="Confidential Oil Price Report",
        content=(
            "Brent crude prices increased due to supply "
            "disruptions and geopolitical uncertainty."
        ),
        classification="Confidential",
        allowed_roles=("OilTrader", "OilManager"),
    ),
    Document(
        document_id="HR-001",
        title="Employee Leave Policy",
        content=(
            "Employees are entitled to annual leave "
            "according to company policy."
        ),
        classification="Internal",
        allowed_roles=("HR", "OilTrader", "OilManager"),
    ),
]


def get_all_documents() -> list[Document]:
    """Return documents available in the demonstration store."""
    return DOCUMENTS


def get_authorized_documents(user) -> list[Document]:
    """Return only documents the user is authorized to access."""
    from app.authorization import can_access_document

    return [
        document
        for document in DOCUMENTS
        if can_access_document(user, document)
    ]
