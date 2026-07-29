from database import SessionLocal
from services.memory_service import save_memory, search_memories


def main():
    db = SessionLocal()

    try:
        save_memory(
            db,
            "favorite_game",
            "Mike enjoys playing Call of Duty on Xbox.",
            importance=2.0,
        )

        save_memory(
            db,
            "favorite_color",
            "Mike's favorite color is red.",
            importance=2.0,
        )

        save_memory(
            db,
            "career_goal",
            "Mike wants to become a cybersecurity professional.",
            importance=3.0,
        )

        results = search_memories(
            db,
            "What games does Mike like?"
        )

        print("\nSemantic Search Results\n")

        for result in results:
            print(f"Key: {result['key']}")
            print(f"Value: {result['value']}")
            print(f"Similarity: {result['similarity']:.4f}")
            print(f"Score: {result['score']:.4f}")
            print("-" * 40)

    finally:
        db.close()


if __name__ == "__main__":
    main()