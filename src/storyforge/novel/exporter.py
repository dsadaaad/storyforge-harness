from __future__ import annotations

from pathlib import Path

from docx import Document
from ebooklib import epub  # type: ignore[import-untyped]
from pydantic import BaseModel

from storyforge.domain.story import ManuscriptChapter, RightsRecord


class NovelExports(BaseModel):
    markdown: Path
    docx: Path
    epub: Path
    rights: Path


class NovelExporter:
    def export_bundle(
        self,
        title: str,
        chapters: list[ManuscriptChapter],
        rights: RightsRecord,
        output_dir: Path,
    ) -> NovelExports:
        output_dir.mkdir(parents=True, exist_ok=True)
        markdown_path = output_dir / "manuscript.md"
        docx_path = output_dir / "manuscript.docx"
        epub_path = output_dir / "manuscript.epub"
        rights_path = output_dir / "rights.json"

        markdown_sections = [f"# {title}"]
        for chapter in chapters:
            markdown_sections.append(f"## {chapter.title}\n\n{chapter.content}")
        markdown_path.write_text("\n\n".join(markdown_sections) + "\n", encoding="utf-8")

        document = Document()
        document.add_heading(title, level=0)
        for chapter in chapters:
            document.add_heading(chapter.title, level=1)
            document.add_paragraph(chapter.content)
        document.save(str(docx_path))

        book = epub.EpubBook()
        book.set_identifier(f"storyforge-{title}")
        book.set_title(title)
        book.set_language("zh-CN")
        epub_chapters: list[epub.EpubHtml] = []
        for chapter in chapters:
            item = epub.EpubHtml(
                title=chapter.title,
                file_name=f"chapter-{chapter.ordinal}.xhtml",
                lang="zh-CN",
            )
            item.content = f"<h1>{chapter.title}</h1><p>{chapter.content}</p>"
            book.add_item(item)
            epub_chapters.append(item)
        book.toc = tuple(epub_chapters)
        book.spine = ["nav", *epub_chapters]
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        epub.write_epub(epub_path, book)

        rights_path.write_text(rights.model_dump_json(indent=2), encoding="utf-8")
        return NovelExports(
            markdown=markdown_path,
            docx=docx_path,
            epub=epub_path,
            rights=rights_path,
        )
