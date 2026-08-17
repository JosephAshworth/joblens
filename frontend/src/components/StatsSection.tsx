import { useState } from "react";
import * as api from "../api/client";
import type { Document, DocumentContentResponse } from "../types/api";

interface StatsSectionProps {
  documents: Document[];
}

function stripFileExtension(filename: string): string {
  return filename.replace(/\.[^/.]+$/, "");
}

function getDocumentTypeLabel(doc: Document): string {
  if (doc.source === "pdf") return "PDF";
  if (doc.source === "text") return "Text";
  if (doc.filename.toLowerCase().endsWith(".pdf")) return "PDF";
  return "Text";
}

export function StatsSection({ documents }: StatsSectionProps) {
  const [selectedDocContent, setSelectedDocContent] =
    useState<DocumentContentResponse | null>(null);
  const [contentError, setContentError] = useState<string | null>(null);
  const [loadingDocId, setLoadingDocId] = useState<number | null>(null);

  const totalChunks = documents.reduce(
    (sum, doc) => sum + (doc.chunk_count ?? 0),
    0
  );
  const recentDocs = documents.slice(0, 5);

  const openContentPreview = async (documentId: number) => {
    setLoadingDocId(documentId);
    setContentError(null);
    try {
      const response = await api.getDocumentContent(documentId);
      setSelectedDocContent(response);
    } catch (error) {
      setContentError(
        error instanceof Error
          ? error.message
          : "Failed to load document preview."
      );
    } finally {
      setLoadingDocId(null);
    }
  };

  return (
    <section className="surface-card">
      <div className="mb-5 flex items-center justify-between">
        <h2 className="text-xl font-semibold text-slate-900">Stats</h2>
        <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
          Live
        </span>
      </div>

      <div className="mb-6 grid grid-cols-2 gap-4">
        <div className="rounded-xl border border-indigo-100 bg-gradient-to-b from-indigo-50 to-indigo-100/50 p-4 text-center">
          <p className="text-3xl font-semibold tracking-tight text-indigo-700">
            {documents.length}
          </p>
          <p className="mt-1 text-xs font-medium text-indigo-600">
            Documents Uploaded
          </p>
        </div>
        <div className="rounded-xl border border-emerald-100 bg-gradient-to-b from-emerald-50 to-emerald-100/50 p-4 text-center">
          <p className="text-3xl font-semibold tracking-tight text-emerald-700">
            {totalChunks}
          </p>
          <p className="mt-1 text-xs font-medium text-emerald-600">
            Total Chunks Stored
          </p>
        </div>
      </div>

      <div>
        <h3 className="mb-2 text-sm font-semibold text-slate-700">
          Recently Uploaded
        </h3>
        {recentDocs.length === 0 ? (
          <p className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm italic text-slate-500">
            No documents yet.
          </p>
        ) : (
          <ul className="space-y-2">
            {recentDocs.map((doc) => (
              <li
                key={doc.id}
                className="flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm"
              >
                <div className="min-w-0">
                  <span className="block truncate font-medium text-slate-800">
                    {stripFileExtension(doc.filename)}
                  </span>
                  <span className="text-xs text-slate-400">
                    {getDocumentTypeLabel(doc)} • {doc.chunk_count ?? 0} chunks •{" "}
                    {new Date(doc.upload_date).toLocaleDateString()}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => openContentPreview(doc.id)}
                  disabled={loadingDocId === doc.id}
                  className="ml-3 shrink-0 rounded-md border border-indigo-200 bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-700 transition hover:bg-indigo-100 disabled:opacity-60"
                >
                  {loadingDocId === doc.id ? "Loading..." : "View"}
                </button>
              </li>
            ))}
          </ul>
        )}

        {contentError && (
          <p className="mt-3 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-700">
            {contentError}
          </p>
        )}
      </div>

      {selectedDocContent && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/45 p-4">
          <div className="max-h-[80vh] w-full max-w-2xl overflow-hidden rounded-xl border border-slate-200 bg-white shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3">
              <div>
                <h3 className="text-sm font-semibold text-slate-900">
                  {selectedDocContent.filename}
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedDocContent.chunk_count ?? 0} chunks
                  {selectedDocContent.source
                    ? ` • ${selectedDocContent.source}`
                    : ""}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setSelectedDocContent(null)}
                className="rounded-md border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                Close
              </button>
            </div>
            <div className="max-h-[65vh] overflow-y-auto px-4 py-3">
              <pre className="whitespace-pre-wrap text-xs leading-5 text-slate-700">
                {selectedDocContent.content}
              </pre>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
