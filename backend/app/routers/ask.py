from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas import AskRequest, AskResponse
from backend.app.services import document_service

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
def ask(request: AskRequest, db: Session = Depends(get_db)):
    return document_service.ask_question(
        db=db,
        question=request.question,
        document_ids=request.document_ids,
    )
