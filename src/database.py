import sqlite3
from pathlib import Path


class DatabaseRepository:
    def __init__(self, path: str | Path):
        self._connection = sqlite3.connect(path)
        self._connection.row_factory = sqlite3.Row
        with self._connection:
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL CHECK (length(name) <= 256),
                    message TEXT NOT NULL CHECK (length(message) <= 8096)
                )
            """)

    def close(self) -> None:
        self._connection.close()

    def get_by_id(self, comment_id: int) -> dict | None:
        self._validate_id(comment_id)
        row = self._connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?", (comment_id,)
        ).fetchone()
        if row is None:
            return None
        return dict(row)

    def get_by_name(self, username: str) -> list[dict]:
        self._validate_text(username, "name", 256)
        rows = self._connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        )
        return [dict(row) for row in rows]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        self._validate_id(comment_id)
        self._validate_text(username, "name", 256)
        self._validate_text(message, "message", 8096)
        with self._connection:
            self._connection.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, username, message),
            )
        return True

    def update(self, comment_id: int, new_message: str) -> bool:
        self._validate_id(comment_id)
        self._validate_text(new_message, "message", 8096)
        with self._connection:
            cursor = self._connection.execute(
                "UPDATE comments SET message = ? WHERE id = ?", (new_message, comment_id)
            )
        return cursor.rowcount == 1

    def delete(self, comment_id: int) -> bool:
        self._validate_id(comment_id)
        with self._connection:
            cursor = self._connection.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        return cursor.rowcount == 1

    @staticmethod
    def _validate_id(comment_id: int) -> None:
        if type(comment_id) is not int:
            raise TypeError("id должен быть целым числом")

    @staticmethod
    def _validate_text(value: str, field: str, max_length: int) -> None:
        if not isinstance(value, str):
            raise TypeError(f"{field} должен быть строкой")
        if len(value) > max_length:
            raise ValueError(f"{field} должен содержать не больше {max_length} символов")

