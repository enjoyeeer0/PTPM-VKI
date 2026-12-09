from dataclasses import dataclass
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class TriangleResult:
    triangle_type: str
    error_message: str


class TriangleRepository:
    def __init__(self, path: str | Path):
        self._connection = sqlite3.connect(path)
        with self._connection:
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS triangles (
                    side_a TEXT NOT NULL,
                    side_b TEXT NOT NULL,
                    side_c TEXT NOT NULL,
                    triangle_type TEXT NOT NULL,
                    error_message TEXT NOT NULL,
                    PRIMARY KEY (side_a, side_b, side_c)
                )
            """)

    def close(self) -> None:
        self._connection.close()

    def get(self, sides: tuple[str, str, str]) -> TriangleResult | None:
        row = self._connection.execute(
            "SELECT triangle_type, error_message FROM triangles"
            " WHERE side_a = ? AND side_b = ? AND side_c = ?",
            sides,
        ).fetchone()
        if row is None:
            return None
        return TriangleResult(*row)

    def add(self, sides: tuple[str, str, str], result: TriangleResult) -> None:
        with self._connection:
            self._connection.execute(
                "INSERT INTO triangles (side_a, side_b, side_c, triangle_type, error_message)"
                " VALUES (?, ?, ?, ?, ?) ON CONFLICT (side_a, side_b, side_c) DO NOTHING",
                (*sides, result.triangle_type, result.error_message),
            )

    def delete(self, sides: tuple[str, str, str]) -> bool:
        with self._connection:
            cursor = self._connection.execute(
                "DELETE FROM triangles WHERE side_a = ? AND side_b = ? AND side_c = ?", sides
            )
        return cursor.rowcount == 1
