from sqlalchemy.orm import Session

import models


def save_memory(database: Session, key: str, value: str) -> models.Memory:
    memory = (
        database.query(models.Memory)
        .filter(models.Memory.key == key)
        .first()
    )

    if memory:
        memory.value = value
    else:
        memory = models.Memory(key=key, value=value)
        database.add(memory)

    database.commit()
    database.refresh(memory)

    return memory


def get_memories(database: Session) -> list[models.Memory]:
    return database.query(models.Memory).order_by(models.Memory.id).all()


def get_memory(database: Session, key: str) -> models.Memory | None:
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

def build_memory_context(database: Session) -> str:
    memories = get_memories(database)

    if not memories:
        return "No long-term memories."

    lines = []

    for memory in memories:
        lines.append(f"- {memory.key}: {memory.value}")

    return "\n".join(lines)