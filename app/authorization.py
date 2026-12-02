
from app.document_store import Document
from app.security import DemoUser


CLASSIFICATION_LEVELS = {
    "Public": 1,
    "Internal": 2,
    "Confidential": 3,
}

ROLE_CLEARANCE = {
    "HR": 2,
    "OilTrader": 3,
    "OilManager": 3,
}



def can_access_document(
    user: DemoUser,
    document: Document,
) -> bool:

    if not user.roles:
        return False

    required_level = CLASSIFICATION_LEVELS.get(
        document.classification
    )

    # Unknown classifications must be denied.
    if required_level is None:
        return False

    # At least one role must satisfy BOTH conditions.
    return any(
        role in document.allowed_roles
        and ROLE_CLEARANCE.get(role, 0) >= required_level
        for role in user.roles
    )

def filter_authorized_documents(
    user: DemoUser,
    documents: list[Document],
) -> list[Document]:
    """
    Return only documents the employee is authorized to access.
    """

    return [
        document
        for document in documents
        if can_access_document(user, document)
    ]
