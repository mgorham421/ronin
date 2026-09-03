from typing import Final

import ollama


EMBEDDING_MODEL: Final[str] = "nomic-embed-text:latest"


def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical embedding vector.
    """

    cleaned_text = text.strip()

    if not cleaned_text:
        raise ValueError("Cannot generate an embedding for empty text.")

    try:
        response = ollama.embed(
            model=EMBEDDING_MODEL,
            input=cleaned_text,
        )

        embeddings = response["embeddings"]

        if not embeddings:
            raise RuntimeError(
                "Ollama returned an empty embeddings list."
            )

        return embeddings[0]

    except Exception as error:
        raise RuntimeError(
            f"Unable to generate embedding: {error}"
        ) from error