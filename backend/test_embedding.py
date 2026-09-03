from math import sqrt

from services.embedding_service import generate_embedding


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float],
) -> float:
    if len(vector_a) != len(vector_b):
        raise ValueError("Embedding vectors must have the same length.")

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = sqrt(sum(a * a for a in vector_a))
    magnitude_b = sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def test_semantic_similarity() -> None:
    saved_memory = "Mike enjoys playing Call of Duty on Xbox."

    related_question = "What video games does Mike like?"

    unrelated_question = "What type of food does Mike enjoy?"

    memory_embedding = generate_embedding(saved_memory)

    related_embedding = generate_embedding(related_question)

    unrelated_embedding = generate_embedding(unrelated_question)

    related_score = cosine_similarity(
        memory_embedding,
        related_embedding,
    )

    unrelated_score = cosine_similarity(
        memory_embedding,
        unrelated_embedding,
    )

    print(f"Saved memory: {saved_memory}")
    print()

    print(f"Related question: {related_question}")
    print(f"Similarity score: {related_score:.4f}")
    print()

    print(f"Unrelated question: {unrelated_question}")
    print(f"Similarity score: {unrelated_score:.4f}")


if __name__ == "__main__":
    test_semantic_similarity()