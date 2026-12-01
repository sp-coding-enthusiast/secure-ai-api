
from app.document_store import Document
from app.security import DemoUser


def can_access_document(
    user: DemoUser,
    document: Document,
) -> bool:
    """
    Check whether the employee has permission
    to access a document.
    """

    if not user.roles:
        return False

    return any(
        role in document.allowed_roles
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
