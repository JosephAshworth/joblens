import { useCallback, useState } from "react";
import type { Document } from "../types/api";
import * as api from "../api/client";

export function useDocuments() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchDocuments = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const docs = await api.getDocuments();
      setDocuments(docs);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch documents");
    } finally {
      setLoading(false);
    }
  }, []);

  const removeDocument = useCallback(async (id: number) => {
    setError(null);
    try {
      await api.deleteDocument(id);
      setDocuments((prev) => prev.filter((doc) => doc.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete document");
      throw err;
    }
  }, []);

  return { documents, loading, error, fetchDocuments, removeDocument, setDocuments };
}
