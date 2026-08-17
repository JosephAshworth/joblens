import { useState } from "react";
import type { AskResponse, Document } from "../types/api";
import * as api from "../api/client";

interface AskSectionProps {
  documents: Document[];
}

function getDocumentTypeLabel(doc: Document): string {
  if (doc.source === "pdf") return "PDF";
  if (doc.source === "text") return "Text";

  if (doc.filename.toLowerCase().endsWith(".pdf")) return "PDF";
  return "Text";
}

function stripFileExtension(filename: string): string {
  return filename.replace(/\.[^/.]+$/, "");
}

export function AskSection({ documents }: AskSectionProps) {
  const [question, setQuestion] = useState("");
  const [selectedDocIds, setSelectedDocIds] = useState<number[]>([]);
  const [response, setResponse] = useState<AskResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showSources, setShowSources] = useState(false);

  const toggleDocId = (id: number) => {
    setSelectedDocIds((prev) =>
      prev.includes(id) ? prev.filter((d) => d !== id) : [...prev, id]
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;

    setLoading(true);
    setError(null);
    setResponse(null);
    try {
      const result = await api.askQuestion({
        question,
        document_ids: selectedDocIds.length > 0 ? selectedDocIds : undefined,
      });
      setResponse(result);
      setShowSources(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to get answer");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="surface-card">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-slate-900">Ask Questions</h2>
          <p className="mt-1 text-sm text-slate-500">
            Query across all documents or narrow to selected files.
          </p>
        </div>
        <span className="rounded-full bg-violet-50 px-3 py-1 text-xs font-medium text-violet-700">
          Retrieval
        </span>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        <div>
          <label
            htmlFor="question"
            className="mb-1.5 block text-sm font-medium text-slate-700"
          >
            Your question
          </label>
          <input
            id="question"
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. Which roles require Kubernetes experience?"
            className="input-base"
          />
        </div>

        {documents.length > 0 && (
          <div>
            <p className="mb-2 text-sm font-medium text-slate-700">
              Filter by documents (optional)
            </p>
            <div className="flex flex-wrap gap-2">
              {documents.map((doc) => (
                <label
                  key={doc.id}
                  className={`inline-flex cursor-pointer items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-medium transition ${
                    selectedDocIds.includes(doc.id)
                      ? "border-indigo-300 bg-indigo-50 text-indigo-700"
                      : "border-slate-300 bg-white text-slate-600 hover:border-indigo-300 hover:bg-indigo-50/40"
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={selectedDocIds.includes(doc.id)}
                    onChange={() => toggleDocId(doc.id)}
                    className="sr-only"
                  />
                  {stripFileExtension(doc.filename)} ({getDocumentTypeLabel(doc)})
                </label>
              ))}
            </div>
          </div>
        )}

        <button
          type="submit"
          disabled={loading || !question.trim() || documents.length === 0}
          className="btn-primary"
        >
          {loading ? "Searching..." : "Ask"}
        </button>
      </form>

      {documents.length === 0 && (
        <p className="mt-4 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm italic text-slate-500">
          Upload at least one job description to ask questions.
        </p>
      )}

      {error && (
        <p className="mt-4 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700">
          {error}
        </p>
      )}

      {response && (
        <div className="mt-6 space-y-4">
          <div className="rounded-xl border border-indigo-100 bg-gradient-to-br from-indigo-50 to-violet-50 p-4">
            <h3 className="mb-2 text-sm font-semibold text-indigo-900">Answer</h3>
            <p className="whitespace-pre-wrap text-sm leading-6 text-slate-800">
              {response.answer}
            </p>
          </div>

          {response.sources.length > 0 && (
            <div>
              <button
                onClick={() => setShowSources(!showSources)}
                className="flex items-center gap-2 text-sm font-medium text-slate-700 transition hover:text-indigo-600"
              >
                <span>{showSources ? "▼" : "▶"}</span>
                Source chunks ({response.sources.length})
              </button>
              {showSources && (
                <div className="mt-2 space-y-2">
                  {response.sources.map((source, idx) => (
                    <div
                      key={`${source.document_id}-${source.chunk_index}-${idx}`}
                      className="rounded-lg border border-slate-200 bg-slate-50 p-3"
                    >
                      <p className="mb-1 text-xs font-semibold text-indigo-700">
                        {source.filename} (chunk {source.chunk_index})
                      </p>
                      <p className="text-xs leading-5 text-slate-700">
                        {source.content}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
