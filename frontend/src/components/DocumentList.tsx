import { useState } from "react";
import type { Document } from "../types/api";

interface DocumentListProps {
  documents: Document[];
  onDelete: (id: number) => Promise<void>;
  loading?: boolean;
}

function getDocumentTypeLabel(source: string | null): string {
  if (source === "pdf") return "PDF";
  if (source === "text") return "Text";
  return "Document";
}

function stripFileExtension(filename: string): string {
  return filename.replace(/\.[^/.]+$/, "");
}

export function DocumentList({ documents, onDelete, loading }: DocumentListProps) {
  const [deletingId, setDeletingId] = useState<number | null>(null);

  const handleDelete = async (id: number) => {
    setDeletingId(id);
    try {
      await onDelete(id);
    } finally {
      setDeletingId(null);
    }
  };

  if (loading) {
    return <p className="text-sm text-slate-500">Loading documents...</p>;
  }

  if (documents.length === 0) {
    return (
      <p className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm italic text-slate-500">
        No documents uploaded yet. Upload a PDF or paste job description text above.
      </p>
    );
  }

  return (
    <ul className="divide-y divide-slate-200 rounded-xl border border-slate-200 bg-white">
      {documents.map((doc) => (
        <li
          key={doc.id}
          className="flex items-center justify-between px-4 py-3.5 transition hover:bg-slate-50"
        >
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-semibold text-slate-900">
              {stripFileExtension(doc.filename)}
            </p>
            <p className="text-xs text-slate-400">
              {getDocumentTypeLabel(doc.source)} &middot; {doc.chunk_count ?? 0}{" "}
              chunks &middot;{" "}
              {new Date(doc.upload_date).toLocaleString()}
            </p>
          </div>
          <button
            onClick={() => handleDelete(doc.id)}
            disabled={deletingId === doc.id}
            className="ml-4 rounded-lg border border-rose-100 bg-rose-50 px-3 py-1.5 text-xs font-medium text-rose-700 transition hover:bg-rose-100 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {deletingId === doc.id ? "Deleting..." : "Delete"}
          </button>
        </li>
      ))}
    </ul>
  );
}
