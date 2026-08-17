from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas import (
    AskRequest,
    AskResponse,
    DeleteResponse,
    DocumentContentResponse,
    DocumentResponse,
    UploadResponse,
)
from backend.app.services import document_service

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    filename: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    return document_service.upload_document(
        db=db, file=file, text=text, filename=filename
    )


@router.get("/documents", response_model=list[DocumentResponse])
def get_documents(db: Session = Depends(get_db)):
    return document_service.list_documents(db)


@router.get("/documents/{document_id}/content", response_model=DocumentContentResponse)
def get_document_content(document_id: int, db: Session = Depends(get_db)):
    return document_service.get_document_content(db, document_id)


@router.delete("/documents/{document_id}", response_model=DeleteResponse)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    deleted_id = document_service.delete_document(db, document_id)
    return DeleteResponse(message="Document deleted successfully.", id=deleted_id)
