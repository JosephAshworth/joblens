import type {
  AskRequest,
  AskResponse,
  DeleteResponse,
  Document,
  DocumentContentResponse,
  UploadResponse,
} from "../types/api";

const API_BASE = import.meta.env.VITE_API_URL || "";

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function uploadFile(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    body: formData,
  });
  return handleResponse<UploadResponse>(response);
}

export async function uploadText(
  text: string,
  filename: string
): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("text", text);
  formData.append("filename", filename);
  const response = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    body: formData,
  });
  return handleResponse<UploadResponse>(response);
}

export async function getDocuments(): Promise<Document[]> {
  const response = await fetch(`${API_BASE}/documents`);
  return handleResponse<Document[]>(response);
}

export async function deleteDocument(id: number): Promise<DeleteResponse> {
  const response = await fetch(`${API_BASE}/documents/${id}`, {
    method: "DELETE",
  });
  return handleResponse<DeleteResponse>(response);
}

export async function getDocumentContent(
  id: number
): Promise<DocumentContentResponse> {
  const response = await fetch(`${API_BASE}/documents/${id}/content`);
  return handleResponse<DocumentContentResponse>(response);
}

export async function askQuestion(request: AskRequest): Promise<AskResponse> {
  const response = await fetch(`${API_BASE}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  return handleResponse<AskResponse>(response);
}
