from io import BytesIO
from unittest.mock import MagicMock, patch

from langchain_core.documents import Document as LCDocument


class TestPdfUpload:
    def test_pdf_upload_chunks_correctly(self, client, sample_job_text):
        mock_pages = [LCDocument(page_content=sample_job_text, metadata={"page": 0})]

        with patch(
            "backend.app.services.rag_service.PyPDFLoader"
        ) as mock_loader_cls:
            mock_loader = MagicMock()
            mock_loader.load.return_value = mock_pages
            mock_loader_cls.return_value = mock_loader

            response = client.post(
                "/upload",
                files={"file": ("engineer_jd.pdf", BytesIO(b"fake-pdf"), "application/pdf")},
            )

        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "chunk_count" in data
        assert data["chunk_count"] >= 1
        assert isinstance(data["id"], int)


class TestTextUpload:
    def test_text_upload_chunks_correctly(self, client, sample_job_text):
        response = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "backend_role.txt"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "chunk_count" in data
        assert data["chunk_count"] >= 1

    def test_duplicate_filename_handled(self, client, sample_job_text):
        response1 = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "duplicate_jd.txt"},
        )
        response2 = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "duplicate_jd.txt"},
        )

        assert response1.status_code == 200
        assert response2.status_code == 200
        data1 = response1.json()
        data2 = response2.json()
        assert data1["id"] != data2["id"]
        assert data1["chunk_count"] == data2["chunk_count"]
