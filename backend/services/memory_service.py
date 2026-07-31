import json
from math import sqrt

from sqlalchemy.orm import Session

import models
from services.embedding_service import generate_embedding


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float],
) -> float:
    """
    Compare two embedding vectors.

    A higher score means the texts are more semantically related.
    """

    if len(vector_a) != len(vector_b):
        raise ValueError(
            "Embedding vectors must have the same length."
        )

    dot_product = sum(
        value_a * value_b
        for value_a, value_b in zip(vector_a, vector_b)
    )

    magnitude_a = sqrt(
        sum(value * value for value in vector_a)
    )

    magnitude_b = sqrt(
        sum(value * value for value in vector_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)

def find_matching_memory(
    database: Session,
    key: str,
    value: str,
    minimum_similarity: float = 0.80,
) -> models.Memory | None:
    """
    Find an existing memory that likely represents the same fact.

    Exact keys are checked first. If the key differs, semantic similarity
    is used to prevent duplicate memories such as:
    favorite_food = steak
    food_preference = steak
    """

    cleaned_key = key.strip()
    cleaned_value = value.strip()

    exact_memory = (
        database.query(models.Memory)
        .filter(models.Memory.key == cleaned_key)
        .first()
    )

    if exact_memory:
        return exact_memory

    query_text = f"{cleaned_key}: {cleaned_value}"

    matches = search_memories(
        database=database,
        query=query_text,
        limit=1,
        minimum_similarity=minimum_similarity,
    )

    if not matches:
        return None

    match_id = matches[0]["id"]

    return (
        database.query(models.Memory)
        .filter(models.Memory.id == match_id)
        .first()
    )


def save_memory(
    database: Session,
    key: str,
    value: str,
    importance: float = 1.0,
) -> models.Memory:
    """
    Save a new memory or update an existing memory.

    An embedding is generated from both the key and value so the memory
    can later be found by meaning rather than exact wording.
    """

    cleaned_key = key.strip()
    cleaned_value = value.strip()

    if not cleaned_key:
        raise ValueError("Memory key cannot be empty.")

    if not cleaned_value:
        raise ValueError("Memory value cannot be empty.")

    embedding_text = f"{cleaned_key}: {cleaned_value}"
    embedding = generate_embedding(embedding_text)
    embedding_json = json.dumps(embedding)

    memory = find_matching_memory(
        database=database,
        key=cleaned_key,
        value=cleaned_value,
    )

    if memory:
        same_value = (
            memory.value.strip().lower()
            == cleaned_value.lower()
        )

        if same_value:
            current_importance = memory.importance or 1.0
            memory.importance = min(
                current_importance + 0.5,
                10.0,
            )
        else:
            memory.value = cleaned_value
            memory.importance = importance

        memory.embedding = embedding_json

    else:
        memory = models.Memory(
            key=cleaned_key,
            value=cleaned_value,
            embedding=embedding_json,
            importance=importance,
        )
        database.add(memory)

    database.commit()
    database.refresh(memory)

    return memory


def get_memories(database: Session) -> list[models.Memory]:
    return (
        database.query(models.Memory)
        .order_by(models.Memory.id)
        .all()
    )


def get_memory(
    database: Session,
    key: str,
) -> models.Memory | None:
    return (
        database.query(models.Memory)
        .filter(models.Memory.key == key)
        .first()
    )


def delete_memory(database: Session, key: str) -> bool:
    memory = get_memory(database, key)

    if not memory:
        return False

    database.delete(memory)
    database.commit()

    return True


def search_memories(
    database: Session,
    query: str,
    limit: int = 5,
    minimum_similarity: float = 0.0,
) -> list[dict]:
    """
    Search memories using semantic similarity.

    Results are ranked mostly by similarity. Importance gives a small
    boost without allowing an unrelated memory to dominate the ranking.
    """

    cleaned_query = query.strip()

    if not cleaned_query:
        return []

    query_embedding = generate_embedding(cleaned_query)
    memories = get_memories(database)

    results: list[dict] = []

    for memory in memories:
        if not memory.embedding:
            continue

        try:
            memory_embedding = json.loads(memory.embedding)

            similarity = cosine_similarity(
                query_embedding,
                memory_embedding,
            )

            if similarity < minimum_similarity:
                continue

            importance = memory.importance or 1.0

            importance_boost = min(
                max(importance - 1.0, 0.0) * 0.05,
                0.20,
            )

            final_score = similarity + importance_boost

            results.append(
                {
                    "id": memory.id,
                    "key": memory.key,
                    "value": memory.value,
                    "similarity": similarity,
                    "importance": importance,
                    "score": final_score,
                }
            )

        except (
            json.JSONDecodeError,
            TypeError,
            ValueError,
        ):
            continue

    results.sort(
        key=lambda result: result["score"],
        reverse=True,
    )

    return results[:limit]


def build_memory_context(database: Session) -> str:
    """
    Build context containing every saved long-term memory.

    This preserves the behavior your chat system already uses.
    """

    memories = get_memories(database)

    if not memories:
        return "No long-term memories."

    lines = []

    for memory in memories:
        lines.append(f"- {memory.key}: {memory.value}")

    return "\n".join(lines)


def build_relevant_memory_context(
    database: Session,
    query: str,
    limit: int = 5,
    minimum_similarity: float = 0.60,
) -> str:
    """
    Build context using only memories related to the user's message.
    """

    results = search_memories(
        database=database,
        query=query,
        limit=limit,
        minimum_similarity=minimum_similarity,
    )

    if not results:
        return "No relevant long-term memories."

    lines = []

    for result in results:
        lines.append(
            f"- {result['key']}: {result['value']}"
        )

    return "\n".join(lines)