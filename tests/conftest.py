import os
import tempfile
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Set test environment before importing app modules
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["CHROMA_PERSIST_DIR"] = tempfile.mkdtemp()
os.environ["OPENAI_API_KEY"] = "test-api-key"

from backend.app.database import Base, get_db
from backend.app.main import app
from backend.app.models import Document
from backend.app.services import chroma_service


@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_session(test_engine):
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(test_engine, mock_chroma, mock_openai):
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def mock_chroma():
    mock_collection = MagicMock()
    mock_collection.add = MagicMock()
    mock_collection.query = MagicMock(
        return_value={
            "documents": [["Python and FastAPI experience required."]],
            "metadatas": [
                [{"document_id": 1, "filename": "test.pdf", "chunk_index": 0}]
            ],
            "distances": [[0.1]],
        }
    )
    def mock_get(*args, **kwargs):
        include = kwargs.get("include", [])
        if "documents" in include:
            return {
                "ids": ["doc_1_0", "doc_1_1"],
                "documents": [
                    "Python and FastAPI experience required.",
                    "Kubernetes and Docker experience preferred.",
                ],
                "metadatas": [
                    {"document_id": 1, "filename": "test.pdf", "chunk_index": 0},
                    {"document_id": 1, "filename": "test.pdf", "chunk_index": 1},
                ],
            }
        return {"ids": ["doc_1_0", "doc_1_1"]}

    mock_collection.get = MagicMock(side_effect=mock_get)
    mock_collection.delete = MagicMock()

    mock_client = MagicMock()
    mock_client.get_or_create_collection = MagicMock(return_value=mock_collection)

    with patch.object(chroma_service, "get_collection", return_value=mock_collection):
        with patch.object(
            chroma_service, "get_chroma_client", return_value=mock_client
        ):
            yield mock_collection


@pytest.fixture
def mock_openai():
    mock_embedding = MagicMock()
    mock_embedding.embed_documents = MagicMock(
        side_effect=lambda texts: [[0.1] * 1536 for _ in texts]
    )
    mock_embedding.embed_query = MagicMock(return_value=[0.1] * 1536)

    mock_llm = MagicMock()
    mock_llm.invoke = MagicMock(
        return_value=MagicMock(
            content="Based on the job descriptions, Python and FastAPI are commonly required [from: test.pdf]."
        )
    )

    with patch(
        "backend.app.services.rag_service.OpenAIEmbeddings",
        return_value=mock_embedding,
    ):
        with patch(
            "backend.app.services.rag_service.ChatOpenAI",
            return_value=mock_llm,
        ):
            yield {"embeddings": mock_embedding, "llm": mock_llm}


@pytest.fixture
def sample_pdf_bytes():
    """Create a minimal PDF with job description content."""
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)

    buffer = BytesIO()
    writer.write(buffer)
    buffer.seek(0)
    return buffer.getvalue()


@pytest.fixture
def sample_pdf_with_text():
    """Create a PDF with actual text content using pypdf."""
    from pypdf import PdfReader

    # Create a simple text-based approach: use a PDF with embedded text
    # For testing, we'll mock PyPDFLoader instead in upload tests
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    buffer = BytesIO()
    writer.write(buffer)
    buffer.seek(0)
    return buffer.getvalue()


@pytest.fixture
def sample_job_text():
    return (
        "Senior Software Engineer\n\n"
        "We are looking for a Senior Software Engineer with strong Python experience. "
        "Required skills: Python, FastAPI, PostgreSQL, Docker, Kubernetes. "
        "Experience with React and TypeScript is a plus. "
        "You will build scalable backend services on AWS cloud platform. "
        "Minimum 5 years of experience required."
    )
