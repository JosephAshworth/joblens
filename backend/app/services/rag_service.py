import os
import re
import tempfile

from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.app.config import settings

SYSTEM_PROMPT = """You are a helpful assistant analyzing job descriptions. Answer the user's question based ONLY on the provided job description excerpts below.

When the answer is found, explicitly name the relevant job title(s) in the response. Use the job names exactly as provided in the context labels.

Response format requirements:
1) Write plain, natural prose in 2-4 sentences.
2) Do not use bullet points, numbered lists, markdown, or label prefixes.
3) Keep the wording conversational and complete, while concise.
4) If you mention multiple jobs, include explicit evidence for each named job.
5) Mention each job title at most once in the final answer.

Grounding rules:
- Only include a job if the required skill/technology is explicitly present for that job in the provided excerpts.
- Do not infer requirements from related technologies.
- Treat different technologies as distinct unless the excerpt explicitly equates them (for example, AWS is not Azure).
- If a named job lacks direct evidence for the asked requirement, do not include it in the answer.

Do not mention file names, document names, source labels, or bracketed citations in the answer. Do not output tokens like "Job:" or "RoleTitle:" in the final answer.

If the answer cannot be found in the provided context, say "I don't have enough information in the uploaded job descriptions to answer this question."

Do not make up or infer information not explicitly stated in the context."""


def get_text_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
    )


def get_embeddings_client() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=settings.openai_api_key,
    )


def get_llm_client() -> ChatOpenAI:
    return ChatOpenAI(
        model="gpt-4o-mini",
        openai_api_key=settings.openai_api_key,
        temperature=0,
    )


def load_pdf(file_bytes: bytes, filename: str) -> list:
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        loader = PyPDFLoader(tmp_path)
        pages = loader.load()
        for page in pages:
            page.metadata["filename"] = filename
        return pages
    finally:
        os.unlink(tmp_path)


def load_text(text: str, filename: str) -> list:
    from langchain_core.documents import Document

    return [Document(page_content=text, metadata={"filename": filename})]


def chunk_content(documents: list) -> list[str]:
    splitter = get_text_splitter()
    chunks = splitter.split_documents(documents)
    return [chunk.page_content for chunk in chunks]


def generate_embeddings(chunks: list[str]) -> list[list[float]]:
    embeddings_client = get_embeddings_client()
    return embeddings_client.embed_documents(chunks)


def generate_answer(question: str, context_chunks: list[dict]) -> str:
    if not context_chunks:
        return (
            "I don't have enough information in the uploaded job descriptions "
            "to answer this question."
        )

    context_parts = []
    job_titles = []
    for index, chunk in enumerate(context_chunks, start=1):
        job_name = chunk.get("job_name", "Unknown Job")
        job_titles.append(job_name)
        context_parts.append(
            f"RoleTitle: {job_name}\nExcerpt {index}:\n{chunk['content']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    llm = get_llm_client()
    messages = [
        ("system", SYSTEM_PROMPT),
        (
            "human",
            f"Context:\n{context}\n\nQuestion: {question}",
        ),
    ]
    response = llm.invoke(messages)
    filenames = [chunk.get("filename", "") for chunk in context_chunks]
    return normalize_citation_format(response.content, filenames, job_titles)


def _deduplicate_job_mentions(answer: str, job_titles: list[str]) -> str:
    deduped = answer
    seen = set()
    unique_titles = []
    for title in job_titles:
        normalized_key = " ".join(title.lower().split())
        if title and normalized_key not in seen:
            seen.add(normalized_key)
            unique_titles.append(title)

    for title in unique_titles:
        escaped = re.escape(title)
        pair_pattern = re.compile(
            rf"({escaped})\s*(?:,\s*|\s+and\s+)\1\b",
            flags=re.IGNORECASE,
        )
        while pair_pattern.search(deduped):
            deduped = pair_pattern.sub(r"\1", deduped)

    return deduped


def normalize_citation_format(
    answer: str, filenames: list[str], job_titles: list[str]
) -> str:
    """Remove citation-style phrases and filename mentions from answers."""
    normalized = re.sub(
        r"\[from:\s*([^\]]+)\]",
        "",
        answer,
        flags=re.IGNORECASE,
    )
    normalized = re.sub(
        r"\(.*?according to.*?\)",
        "",
        normalized,
        flags=re.IGNORECASE,
    )
    normalized = re.sub(
        r"\baccording to\b",
        "",
        normalized,
        flags=re.IGNORECASE,
    )
    normalized = re.sub(
        r"\(source:[^)]+\)",
        "",
        normalized,
        flags=re.IGNORECASE,
    )
    normalized = re.sub(
        r"\b(Job|RoleTitle)\s*:\s*",
        "",
        normalized,
        flags=re.IGNORECASE,
    )
    normalized = re.sub(r"^\s*[-*]\s*", "", normalized, flags=re.MULTILINE)
    normalized = re.sub(r"^\s*\d+[.)]\s*", "", normalized, flags=re.MULTILINE)
    for filename in filenames:
        # Only strip explicit file names (with extensions). Keep job names.
        if filename and "." in filename:
            normalized = re.sub(
                re.escape(filename),
                "",
                normalized,
                flags=re.IGNORECASE,
            )
    normalized = re.sub(
        r"\.((pdf)|(txt))\b",
        "",
        normalized,
        flags=re.IGNORECASE,
    )
    normalized = re.sub(r"\s*:\s*-\s*", " ", normalized)
    normalized = re.sub(r"^\s*-\s*$", "", normalized, flags=re.MULTILINE)
    normalized = re.sub(r"\s{2,}", " ", normalized)
    normalized = re.sub(r"\s+([,.;:!?])", r"\1", normalized)
    normalized = re.sub(r"\(\s*\)", "", normalized)
    normalized = _deduplicate_job_mentions(normalized, job_titles)
    return normalized.strip()
