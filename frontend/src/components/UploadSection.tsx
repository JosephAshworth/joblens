import { useCallback, useState } from "react";
import type { Document } from "../types/api";
import * as api from "../api/client";
import { DocumentList } from "./DocumentList";

interface UploadSectionProps {
  documents: Document[];
  onUploadSuccess: () => void;
  onDelete: (id: number) => Promise<void>;
  documentsLoading?: boolean;
}

export function UploadSection({
  documents,
  onUploadSuccess,
  onDelete,
  documentsLoading,
}: UploadSectionProps) {
  const [text, setText] = useState("");
  const [filename, setFilename] = useState("pasted_jd.txt");
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleUploadSuccess = (chunkCount: number, name: string) => {
    setMessage(`Uploaded "${name}" — ${chunkCount} chunks stored.`);
    setError(null);
    onUploadSuccess();
  };

  const uploadFile = async (file: File) => {
    setUploading(true);
    setMessage(null);
    setError(null);
    try {
      const result = await api.uploadFile(file);
      handleUploadSuccess(result.chunk_count, file.name);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) uploadFile(file);
    e.target.value = "";
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) uploadFile(file);
  }, []);

  const handleTextSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;

    setUploading(true);
    setMessage(null);
    setError(null);
    try {
      const result = await api.uploadText(text, filename);
      handleUploadSuccess(result.chunk_count, filename);
      setText("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <section className="surface-card">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-slate-900">
            Upload Job Descriptions
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Add PDFs or paste text to build your retrieval index.
          </p>
        </div>
        <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-700">
          Ingestion
        </span>
      </div>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        className={`mb-5 flex flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 transition ${
          dragOver
            ? "border-indigo-400 bg-indigo-50/80"
            : "border-slate-300 bg-slate-50 hover:border-indigo-300 hover:bg-indigo-50/40"
        }`}
      >
        <p className="mb-2 text-sm font-medium text-slate-700">
          Drag and drop a PDF here
        </p>
        <p className="mb-4 text-xs text-slate-500">or use the file picker</p>
        <label className="btn-primary cursor-pointer">
          Choose PDF file
          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileChange}
            className="hidden"
            disabled={uploading}
          />
        </label>
      </div>

      <form onSubmit={handleTextSubmit} className="space-y-4">
        <div>
          <label
            htmlFor="filename"
            className="mb-1.5 block text-sm font-medium text-slate-700"
          >
            Filename
          </label>
          <input
            id="filename"
            type="text"
            value={filename}
            onChange={(e) => setFilename(e.target.value)}
            className="input-base"
          />
        </div>
        <div>
          <label
            htmlFor="jd-text"
            className="mb-1.5 block text-sm font-medium text-slate-700"
          >
            Or paste job description text
          </label>
          <textarea
            id="jd-text"
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={6}
            placeholder="Paste job description text here..."
            className="input-base min-h-36 resize-y"
          />
        </div>
        <button
          type="submit"
          disabled={uploading || !text.trim()}
          className="btn-primary"
        >
          {uploading ? "Uploading..." : "Submit Text"}
        </button>
      </form>

      {message && (
        <p className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
          {message}
        </p>
      )}
      {error && (
        <p className="mt-4 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700">
          {error}
        </p>
      )}

      <div className="mt-7">
        <h3 className="mb-2 text-sm font-semibold text-slate-700">
          Uploaded Documents
        </h3>
        <DocumentList
          documents={documents}
          onDelete={onDelete}
          loading={documentsLoading}
        />
      </div>
    </section>
  );
}
