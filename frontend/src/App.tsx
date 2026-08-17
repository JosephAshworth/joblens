import { useEffect } from "react";
import { AskSection } from "./components/AskSection";
import { StatsSection } from "./components/StatsSection";
import { UploadSection } from "./components/UploadSection";
import { useDocuments } from "./hooks/useApi";

function App() {
  const { documents, loading, fetchDocuments, removeDocument } = useDocuments();

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-indigo-400/30 bg-gradient-to-r from-indigo-700 via-indigo-600 to-violet-600 text-white shadow-lg shadow-indigo-900/20">
        <div className="mx-auto max-w-6xl px-4 py-8">
          <div className="inline-flex items-center gap-2 rounded-full border border-white/25 bg-white/10 px-3 py-1 text-xs font-medium uppercase tracking-wide text-indigo-100">
            AI Job Analysis Workspace
          </div>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight">JobLens</h1>
          <p className="mt-2 max-w-2xl text-sm text-indigo-100/90">
            Upload job descriptions, run semantic retrieval, and ask grounded
            questions across every document.
          </p>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8 lg:py-10">
        <div className="grid gap-8 lg:grid-cols-3 lg:items-start">
          <div className="space-y-8 lg:col-span-2">
            <UploadSection
              documents={documents}
              onUploadSuccess={fetchDocuments}
              onDelete={removeDocument}
              documentsLoading={loading}
            />
            <AskSection documents={documents} />
          </div>
          <div className="lg:sticky lg:top-6">
            <StatsSection documents={documents} />
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
