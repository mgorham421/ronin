import json

from sqlalchemy import func
from sqlalchemy.orm import Session

import models
from services.embedding_service import generate_embedding


def split_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[str]:
    """
    Split text into overlapping chunks.
    """

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        chunks.append(text[start:end])

        start += chunk_size - overlap

    return chunks



def save_document_text(
    database: Session,
    filename: str,
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[models.DocumentChunk]:
    """
    Split a document into chunks, generate embeddings,
    and save each chunk into the database.
    """

    filename = filename.strip()

    if not filename:
        raise ValueError("Filename cannot be empty.")

    chunks = split_text(
        text=text,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    if not chunks:
        raise ValueError("Document contains no text.")

    saved_chunks = []

    for index, chunk in enumerate(chunks):
        embedding = generate_embedding(chunk)

        document_chunk = models.DocumentChunk(
            filename=filename,
            chunk_index=index,
            content=chunk,
            embedding=json.dumps(embedding),
        )

        database.add(document_chunk)
        saved_chunks.append(document_chunk)

    database.commit()

    for chunk in saved_chunks:
        database.refresh(chunk)

    return saved_chunks
def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float],
) -> float:
    """
    Calculate cosine similarity between two embedding vectors.
    """

    if len(vector_a) != len(vector_b):
        raise ValueError("Embedding vectors must have the same length.")

    dot_product = sum(
        a * b
        for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = sum(
        value * value
        for value in vector_a
    ) ** 0.5

    magnitude_b = sum(
        value * value
        for value in vector_b
    ) ** 0.5

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def search_document_chunks(
    database: Session,
    query: str,
    limit: int = 5,
    min_similarity: float = 0.50,
) -> list[tuple[models.DocumentChunk, float]]:
    """
    Search saved document chunks using semantic similarity.
    """

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty.")

    query_embedding = generate_embedding(query)

    document_chunks = (
        database.query(models.DocumentChunk)
        .filter(models.DocumentChunk.embedding.isnot(None))
        .all()
    )

    results = []

    for chunk in document_chunks:
        chunk_embedding = json.loads(chunk.embedding)

        similarity = cosine_similarity(
            query_embedding,
            chunk_embedding,
        )

        if similarity >= min_similarity:
            results.append(
                (chunk, similarity)
            )

    results.sort(
        key=lambda item: item[1],
        reverse=True,
    )

    return results[:limit]


def delete_document_chunks(
    database: Session,
    filename: str,
) -> int:
    """
    Delete all stored chunks for a document filename.
    """

    deleted_count = (
        database.query(models.DocumentChunk)
        .filter(models.DocumentChunk.filename == filename)
        .delete(synchronize_session=False)
    )

    database.commit()

    return deleted_count

def list_documents(
    database: Session,
) -> list[dict]:
    """
    List indexed documents and their number of stored chunks.
    """

    documents = (
        database.query(
            models.DocumentChunk.filename,
            func.count(models.DocumentChunk.filename).label("chunk_count"),
        )
        .group_by(models.DocumentChunk.filename)
        .order_by(models.DocumentChunk.filename)
        .all()
    )

    return [
        {
            "filename": filename,
            "chunk_count": chunk_count,
        }
        for filename, chunk_count in documents
    ]