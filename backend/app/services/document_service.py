import re

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.models import Document
from backend.app.schemas import (
    AskResponse,
    DocumentContentResponse,
    SourceChunk,
    UploadResponse,
)
from backend.app.services import chroma_service, rag_service


def _job_name_from_filename(filename: str) -> str:
    return filename.rsplit(".", 1)[0] if "." in filename else filename


def _normalize_preview_chunk(chunk: str) -> str:
    """Normalize extracted chunk text for human-readable preview rendering."""
    normalized = chunk.replace("\r\n", "\n").replace("\r", "\n")
    # Merge hard-wrapped PDF lines into natural sentence flow.
    normalized = re.sub(r"\s*\n\s*", " ", normalized)
    normalized = re.sub(r"\s{2,}", " ", normalized)
    return normalized.strip()


def upload_document(
    db: Session,
    file: UploadFile | None = None,
    text: str | None = None,
    filename: str | None = None,
) -> UploadResponse:
    if file is not None:
        file_bytes = file.file.read()
        doc_filename = file.filename or "uploaded.pdf"
        documents = rag_service.load_pdf(file_bytes, doc_filename)
        source = "pdf"
    elif text is not None:
        doc_filename = filename or "pasted_text.txt"
        documents = rag_service.load_text(text, doc_filename)
        source = "text"
    else:
        raise HTTPException(
            status_code=400,
            detail="Either a file or text content must be provided.",
        )

    chunks = rag_service.chunk_content(documents)
    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No content could be extracted from the uploaded document.",
        )

    doc = Document(
        filename=doc_filename,
        chunk_count=len(chunks),
        source=source,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    try:
        embeddings = rag_service.generate_embeddings(chunks)
        chroma_service.add_chunks(doc.id, doc_filename, chunks, embeddings)
    except Exception as e:
        db.delete(doc)
        db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process document: {str(e)}",
        ) from e

    return UploadResponse(id=doc.id, chunk_count=len(chunks))


def list_documents(db: Session) -> list[Document]:
    return db.query(Document).order_by(Document.upload_date.desc()).all()


def delete_document(db: Session, document_id: int) -> int:
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    chroma_service.delete_by_document_id(document_id)
    db.delete(doc)
    db.commit()
    return document_id


def get_document_content(db: Session, document_id: int) -> DocumentContentResponse:
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    chunks = chroma_service.get_chunks_by_document_id(document_id)
    if not chunks:
        raise HTTPException(
            status_code=404,
            detail="No stored chunks found for this document.",
        )

    preview_chunks = [_normalize_preview_chunk(chunk) for chunk in chunks]
    preview_chunks = [chunk for chunk in preview_chunks if chunk]

    return DocumentContentResponse(
        id=doc.id,
        filename=doc.filename,
        source=doc.source,
        chunk_count=doc.chunk_count,
        content="\n\n".join(preview_chunks),
    )


def ask_question(
    db: Session,
    question: str,
    document_ids: list[int] | None = None,
) -> AskResponse:
    if document_ids:
        existing = (
            db.query(Document.id)
            .filter(Document.id.in_(document_ids))
            .all()
        )
        existing_ids = {row.id for row in existing}
        missing = set(document_ids) - existing_ids
        if missing:
            raise HTTPException(
                status_code=404,
                detail=f"Document(s) not found: {sorted(missing)}",
            )

    embeddings_client = rag_service.get_embeddings_client()
    query_embedding = embeddings_client.embed_query(question)

    results = chroma_service.query_chunks(
        query_embedding=query_embedding,
        k=5,
        document_ids=document_ids,
    )

    sources: list[SourceChunk] = []
    context_chunks: list[dict] = []

    if results.get("documents") and results["documents"][0]:
        docs = results["documents"][0]
        metadatas = results.get("metadatas", [[]])[0]
        metadata_doc_ids = {
            metadata["document_id"] for metadata in metadatas if "document_id" in metadata
        }
        doc_rows = (
            db.query(Document).filter(Document.id.in_(metadata_doc_ids)).all()
            if metadata_doc_ids
            else []
        )
        doc_name_by_id = {
            doc.id: _job_name_from_filename(doc.filename) for doc in doc_rows
        }

        for doc_text, metadata in zip(docs, metadatas):
            job_name = doc_name_by_id.get(metadata.get("document_id"))
            if not job_name:
                job_name = _job_name_from_filename(metadata["filename"])
            source = SourceChunk(
                content=doc_text,
                document_id=metadata["document_id"],
                filename=metadata["filename"],
                chunk_index=metadata["chunk_index"],
            )
            sources.append(source)
            context_chunks.append(
                {
                    "content": doc_text,
                    "filename": metadata["filename"],
                    "job_name": job_name,
                }
            )

    answer = rag_service.generate_answer(question, context_chunks)
    return AskResponse(answer=answer, sources=sources)
