from backend.app.models import Document


class TestDatabase:
    def test_document_inserted_on_upload(self, client, test_session, sample_job_text):
        response = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "db_test.txt"},
        )

        assert response.status_code == 200
        doc_id = response.json()["id"]

        doc = test_session.query(Document).filter(Document.id == doc_id).first()
        assert doc is not None
        assert doc.filename == "db_test.txt"
        assert doc.chunk_count >= 1
        assert doc.upload_date is not None
        assert doc.source == "text"

    def test_delete_removes_from_postgres_and_chroma(
        self, client, test_session, sample_job_text, mock_chroma
    ):
        upload_response = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "delete_test.txt"},
        )
        doc_id = upload_response.json()["id"]

        delete_response = client.delete(f"/documents/{doc_id}")
        assert delete_response.status_code == 200

        doc = test_session.query(Document).filter(Document.id == doc_id).first()
        assert doc is None
        mock_chroma.delete.assert_called()

    def test_document_content_endpoint_returns_stored_content(
        self, client, sample_job_text
    ):
        upload_response = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "preview_test.txt"},
        )
        doc_id = upload_response.json()["id"]

        content_response = client.get(f"/documents/{doc_id}/content")
        assert content_response.status_code == 200

        data = content_response.json()
        assert data["id"] == doc_id
        assert data["filename"] == "preview_test.txt"
        assert data["chunk_count"] >= 1
        assert "content" in data
        assert len(data["content"]) > 0
