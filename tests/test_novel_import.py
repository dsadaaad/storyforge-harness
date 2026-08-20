import pytest
from docx import Document

from storyforge.domain.story import RightsRecord, RightsScope
from storyforge.novel.importer import ManuscriptImporter


def _rights() -> RightsRecord:
    return RightsRecord(
        source_title="原创测试稿",
        license="ARR",
        scope=RightsScope.OWNED,
        declaration="测试作者确认拥有该文本权利",
    )


def test_text_importer_splits_chinese_chapter_headings(tmp_path) -> None:
    source = tmp_path / "novel.txt"
    source.write_text(
        "第一章 初遇\n林澈在雨中醒来。\n\n第二章 风暴\n城门突然关闭。",
        encoding="utf-8",
    )

    manuscript = ManuscriptImporter().import_file(source, rights=_rights())

    assert [chapter.title for chapter in manuscript.chapters] == ["第一章 初遇", "第二章 风暴"]
    assert manuscript.chapters[1].ordinal == 2
    assert manuscript.chapters[1].content == "城门突然关闭。"
    assert manuscript.rights.source_title == "原创测试稿"


def test_docx_importer_reads_heading_paragraphs(tmp_path) -> None:
    source = tmp_path / "novel.docx"
    document = Document()
    document.add_heading("第一章 归航", level=1)
    document.add_paragraph("飞船越过晨昏线。")
    document.add_heading("第二章 信标", level=1)
    document.add_paragraph("失落信标重新亮起。")
    document.save(source)

    manuscript = ManuscriptImporter().import_file(source, rights=_rights())

    assert len(manuscript.chapters) == 2
    assert manuscript.chapters[0].content == "飞船越过晨昏线。"


def test_importer_refuses_source_without_rights_record(tmp_path) -> None:
    source = tmp_path / "novel.md"
    source.write_text("# 第一章\n正文", encoding="utf-8")

    with pytest.raises(ValueError, match="rights"):
        ManuscriptImporter().import_file(source, rights=None)
