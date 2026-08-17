from unittest.mock import patch

from langchain_core.documents import Document as LCDocument


class TestAsk:
    def test_question_retrieves_relevant_chunks(
        self, client, sample_job_text, mock_chroma
    ):
        upload_response = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "test_jd.txt"},
        )
        assert upload_response.status_code == 200

        response = client.post(
            "/ask",
            json={"question": "What Python frameworks are mentioned?"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "sources" in data
        assert len(data["sources"]) > 0
        mock_chroma.query.assert_called()

    def test_answer_references_source_documents(
        self, client, sample_job_text, mock_openai
    ):
        client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "test_jd.txt"},
        )

        response = client.post(
            "/ask",
            json={"question": "What skills are required?"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert len(data["sources"]) > 0
        for source in data["sources"]:
            assert "content" in source
            assert "document_id" in source
            assert "filename" in source
            assert "chunk_index" in source

    def test_document_filter_limits_search(
        self, client, sample_job_text, mock_chroma
    ):
        upload1 = client.post(
            "/upload",
            data={"text": sample_job_text, "filename": "doc1.txt"},
        )
        upload2 = client.post(
            "/upload",
            data={
                "text": "Frontend Developer role requiring React and Vue.js.",
                "filename": "doc2.txt",
            },
        )
        doc1_id = upload1.json()["id"]

        response = client.post(
            "/ask",
            json={
                "question": "What Python skills are needed?",
                "document_ids": [doc1_id],
            },
        )

        assert response.status_code == 200
        call_kwargs = mock_chroma.query.call_args
        assert call_kwargs is not None
        where_filter = call_kwargs.kwargs.get("where") or call_kwargs[1].get("where")
        assert where_filter is not None
