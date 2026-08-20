from __future__ import annotations

import sqlite3
from pathlib import Path

from pydantic import BaseModel


class MemoryHit(BaseModel):
    kind: str
    title: str
    content: str
    chapter: int | None
    score: float


class StoryMemory:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS story_memory
            USING fts5(kind, title, content, chapter UNINDEXED, tokenize='trigram')
            """
        )

    def close(self) -> None:
        self.connection.close()

    def remember(self, kind: str, title: str, content: str, *, chapter: int | None) -> None:
        with self.connection:
            self.connection.execute(
                "INSERT INTO story_memory(kind, title, content, chapter) VALUES (?, ?, ?, ?)",
                (kind, title, content, chapter),
            )

    def remember_many(self, records: list[tuple[str, str, str, int | None]]) -> None:
        with self.connection:
            self.connection.executemany(
                "INSERT INTO story_memory(kind, title, content, chapter) VALUES (?, ?, ?, ?)",
                records,
            )

    def recall(self, query: str, *, limit: int = 10) -> list[MemoryHit]:
        if not query.strip():
            return []
        rows = self.connection.execute(
            """
            SELECT kind, title, content, chapter, bm25(story_memory) AS score
            FROM story_memory
            WHERE story_memory MATCH ?
            ORDER BY score
            LIMIT ?
            """,
            (query.strip(), limit),
        ).fetchall()
        return [
            MemoryHit(
                kind=row[0],
                title=row[1],
                content=row[2],
                chapter=int(row[3]) if row[3] is not None else None,
                score=float(row[4]),
            )
            for row in rows
        ]
