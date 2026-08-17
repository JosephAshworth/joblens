# JobLens

JobLens is a RAG-powered job description analyser that lets you upload multiple job description PDFs or paste JD text, then ask natural language questions across all uploaded documents using semantic retrieval and LLM-generated answers.

## Why RAG?

Job descriptions are long, unstructured documents with overlapping requirements. A naive approach of sending all documents to an LLM on every question is expensive, slow, and hits context limits. RAG (Retrieval-Augmented Generation) solves this by:

1. **Chunking** documents into manageable segments
2. **Embedding** each chunk into a vector space
3. **Retrieving** only the most relevant chunks for each question
4. **Generating** answers grounded in retrieved context

This architecture delivers grounded answers while keeping costs low and response times fast.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI |
| Vector DB | ChromaDB (persistent mode) |
| Metadata DB | PostgreSQL 15 |
| Embeddings | OpenAI `text-embedding-3-small` |
| LLM | OpenAI `gpt-4o-mini` |
| Orchestration | LangChain |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Testing | pytest |
| Deployment | Docker Compose |

## Prerequisites

- Docker and Docker Compose
- OpenAI API key

## Getting Started

1. Clone the repository and navigate to the project root.

2. Copy `.env` and set your OpenAI API key:

   ```bash
   OPENAI_API_KEY=sk-your-key-here
   ```

3. Start all services:

   ```bash
   docker compose up --build
   ```

4. Open the frontend at [http://localhost:3000](http://localhost:3000).

5. The backend API is available at [http://localhost:8000](http://localhost:8000).

## Running Tests

Requires Python 3.11 or 3.12 (ChromaDB dependencies may not build on 3.14).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
pytest tests/ -v
```

Tests use mocked OpenAI, ChromaDB, and PostgreSQL connections so no external services are required.

## RAG Pipeline

When you ask a question, JobLens follows this flow:

```
Question → Embed question → Search ChromaDB (top 5 chunks) → Build context → GPT-4o-mini → Answer + source chunks
```

1. **Upload**: PDF or text is loaded via LangChain, split with `RecursiveCharacterTextSplitter` (`chunk_size=500`, `chunk_overlap=50`), embedded with `text-embedding-3-small`, and stored in ChromaDB with document metadata in PostgreSQL.

2. **Ask**: Your question is embedded, the top 5 most similar chunks are retrieved from ChromaDB (optionally filtered by document), and passed as context to `gpt-4o-mini` with grounding rules that require role-specific evidence from retrieved excerpts and avoid unsupported cross-technology inference.

3. **Preview**: Recently uploaded documents can be previewed in the UI by fetching reconstructed content from stored chunks.

4. **Delete**: Removing a document cleans up both the PostgreSQL record and all associated ChromaDB embeddings.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/upload` | Upload a PDF file or plain text |
| POST | `/ask` | Ask a question across uploaded documents |
| GET | `/documents` | List all uploaded documents |
| GET | `/documents/{id}/content` | Get reconstructed text content for a document preview |
| DELETE | `/documents/{id}` | Delete a document and its embeddings |

### Notes on `/ask` Responses

- Answers are returned as plain natural prose (no markdown lists or source labels).
- The model is instructed to mention relevant job titles explicitly when evidence exists.
- Source traceability is still available in the `sources` array returned by `/ask` and in the UI's **Source chunks** section.

## Frontend Behavior

- **Uploaded Documents** shows:
  - file name without extension (primary label),
  - document type (`Text`/`PDF`), chunk count, and timestamp (secondary metadata line).
- **Filter by documents** chips display file names without extensions and include document type.
- **Stats → Recently Uploaded** includes:
  - file name without extension,
  - `Text`/`PDF`, chunk count, date on one metadata line,
  - a **View** action that opens a content preview modal.

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `DATABASE_URL` | PostgreSQL connection string |
| `CHROMA_PERSIST_DIR` | Directory for ChromaDB persistent storage |

## Example Questions

- What Python frameworks appear most frequently across these job descriptions?
- Which roles require Kubernetes experience?
- What is the most common cloud platform mentioned?
- Which of these roles would suit someone with React and FastAPI experience?
- What skills are mentioned in every job description?
