from __future__ import annotations

import re
from pathlib import Path

from docx import Document

from storyforge.domain.story import Manuscript, ManuscriptChapter, RightsRecord

CHAPTER_HEADING = re.compile(
    r"^(?:#{1,6}\s*)?(第[零〇一二三四五六七八九十百千万\d]+[章节回卷](?:\s+.*)?)$"
)


class ManuscriptImporter:
    def import_file(self, path: Path, *, rights: RightsRecord | None) -> Manuscript:
        if rights is None:
            raise ValueError("a rights record is required before importing a manuscript")
        suffix = path.suffix.lower()
        if suffix in {".txt", ".md", ".markdown"}:
            text = path.read_text(encoding="utf-8-sig")
        elif suffix == ".docx":
            text = "\n".join(paragraph.text for paragraph in Document(str(path)).paragraphs)
        else:
            raise ValueError(f"unsupported manuscript format: {suffix}")
        return Manuscript(title=path.stem, chapters=self._split(text, path.stem), rights=rights)

    @staticmethod
    def _split(text: str, fallback_title: str) -> list[ManuscriptChapter]:
        chapters: list[ManuscriptChapter] = []
        title: str | None = None
        content: list[str] = []

        def flush() -> None:
            if title is None:
                return
            chapters.append(
                ManuscriptChapter(
                    ordinal=len(chapters) + 1,
                    title=title,
                    content="\n".join(content).strip(),
                )
            )

        for raw_line in text.splitlines():
            line = raw_line.strip()
            match = CHAPTER_HEADING.match(line)
            if match:
                flush()
                title = match.group(1).strip()
                content = []
            elif title is not None:
                content.append(raw_line)
            elif line:
                title = fallback_title
                content.append(raw_line)
        flush()
        return chapters
