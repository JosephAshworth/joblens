from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UploadResponse(BaseModel):
    id: int
    chunk_count: int


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    upload_date: datetime
    chunk_count: Optional[int] = None
    source: Optional[str] = None


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)
    document_ids: Optional[list[int]] = None


class SourceChunk(BaseModel):
    content: str
    document_id: int
    filename: str
    chunk_index: int


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]


class DeleteResponse(BaseModel):
    message: str
    id: int


class DocumentContentResponse(BaseModel):
    id: int
    filename: str
    source: Optional[str] = None
    chunk_count: Optional[int] = None
    content: str
