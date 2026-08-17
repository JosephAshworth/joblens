export interface Document {
  id: number;
  filename: string;
  upload_date: string;
  chunk_count: number | null;
  source: string | null;
}

export interface UploadResponse {
  id: number;
  chunk_count: number;
}

export interface AskRequest {
  question: string;
  document_ids?: number[];
}

export interface SourceChunk {
  content: string;
  document_id: number;
  filename: string;
  chunk_index: number;
}

export interface AskResponse {
  answer: string;
  sources: SourceChunk[];
}

export interface DeleteResponse {
  message: string;
  id: number;
}

export interface DocumentContentResponse {
  id: number;
  filename: string;
  source: string | null;
  chunk_count: number | null;
  content: string;
}

export interface ApiError {
  detail: string;
}
