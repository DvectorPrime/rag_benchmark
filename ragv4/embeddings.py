"""Embed the benchmark Markdown corpus into ragv4's persistent Chroma collection."""

import re
from pathlib import Path

import chromadb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = PROJECT_ROOT / "velostack_rag_benchmark_pack" / "docs"
CHROMA_DIR = Path(__file__).resolve().parent / "chroma_db"
COLLECTION_NAME = "velostack_docs"
CORPUS_NAME = "velostack_rag_benchmark_pack"
CHUNK_SIZE_WORDS = 200
CHUNK_OVERLAP_WORDS = 40
BATCH_SIZE = 100


def parse_frontmatter(content: str) -> tuple[dict[str, str], str]:
    """Return simple scalar YAML frontmatter and the document body."""
    if not content.startswith("---\n"):
        return {}, content

    end = content.find("\n---\n", 4)
    if end == -1:
        return {}, content

    metadata: dict[str, str] = {}
    for line in content[4:end].splitlines():
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*?)\s*$", line)
        if match:
            key, value = match.groups()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            metadata[key] = value

    return metadata, content[end + len("\n---\n") :]


def chunk_text(text: str) -> list[str]:
    """Split text into overlapping word windows sized for the default embedder."""
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + CHUNK_SIZE_WORDS, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = end - CHUNK_OVERLAP_WORDS

    return chunks


def load_documents() -> tuple[list[str], list[str], list[dict[str, str | int]]]:
    """Load Markdown files and produce Chroma IDs, text chunks, and metadata."""
    paths = sorted(DOCS_DIR.glob("*.md"))
    if not paths:
        raise FileNotFoundError(f"No Markdown documents found in {DOCS_DIR}")

    ids = []
    documents = []
    metadatas = []
    for path in paths:
        metadata, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        doc_id = metadata.get("doc_id", path.stem)

        for index, chunk in enumerate(chunk_text(body)):
            ids.append(f"{doc_id}-{index:04d}")
            documents.append(chunk)
            metadatas.append(
                {
                    **metadata,
                    "doc_id": doc_id,
                    "source": path.name,
                    "corpus": CORPUS_NAME,
                    "chunk_index": index,
                }
            )

    return ids, documents, metadatas


def ingest_documents() -> int:
    """Embed and persist the corpus, removing stale chunks from earlier runs."""
    ids, documents, metadatas = load_documents()
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    for start in range(0, len(ids), BATCH_SIZE):
        end = start + BATCH_SIZE
        collection.upsert(
            ids=ids[start:end],
            documents=documents[start:end],
            metadatas=metadatas[start:end],
        )

    current_ids = set(ids)
    existing = collection.get(
        where={"corpus": CORPUS_NAME},
        include=["metadatas"],
    )
    stale_ids = [record_id for record_id in existing["ids"] if record_id not in current_ids]
    for start in range(0, len(stale_ids), BATCH_SIZE):
        collection.delete(ids=stale_ids[start : start + BATCH_SIZE])

    return len(ids)


if __name__ == "__main__":
    total_chunks = ingest_documents()
    print(
        f"Stored {total_chunks} document chunks in "
        f"{CHROMA_DIR} (collection: {COLLECTION_NAME})."
    )
