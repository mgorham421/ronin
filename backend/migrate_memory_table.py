import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).parent / "ronin.db"


def column_exists(
    cursor: sqlite3.Cursor,
    table_name: str,
    column_name: str,
) -> bool:
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()

    return any(column[1] == column_name for column in columns)


def add_column_if_missing(
    cursor: sqlite3.Cursor,
    table_name: str,
    column_name: str,
    column_definition: str,
) -> None:
    if column_exists(cursor, table_name, column_name):
        print(f"Column already exists: {column_name}")
        return

    cursor.execute(
        f"""
        ALTER TABLE {table_name}
        ADD COLUMN {column_name} {column_definition}
        """
    )

    print(f"Added column: {column_name}")


def migrate_database() -> None:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at: {DATABASE_PATH}"
        )

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        add_column_if_missing(
            cursor,
            "memory",
            "embedding",
            "TEXT",
        )

        add_column_if_missing(
            cursor,
            "memory",
            "importance",
            "FLOAT DEFAULT 1.0",
        )

        add_column_if_missing(
            cursor,
            "memory",
            "created_at",
            "DATETIME",
        )

        add_column_if_missing(
            cursor,
            "memory",
            "updated_at",
            "DATETIME",
        )

        cursor.execute(
            """
            UPDATE memory
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
            """
        )

        cursor.execute(
            """
            UPDATE memory
            SET updated_at = CURRENT_TIMESTAMP
            WHERE updated_at IS NULL
            """
        )

        connection.commit()
        print("Memory table migration completed successfully.")

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Migration failed: {error}")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()