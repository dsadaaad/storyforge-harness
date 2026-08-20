import json

from docx import Document

from storyforge.domain.story import ManuscriptChapter, RightsRecord, RightsScope
from storyforge.novel.exporter import NovelExporter


def test_novel_exporter_creates_readable_markdown_docx_epub_and_rights_manifest(tmp_path) -> None:
    rights = RightsRecord(
        source_title="星海纪元",
        license="ARR",
        scope=RightsScope.OWNED,
        declaration="原创作品",
    )
    chapters = [
        ManuscriptChapter(ordinal=1, title="第一章 启程", content="飞船离开港口。"),
        ManuscriptChapter(ordinal=2, title="第二章 信标", content="信标在远方亮起。"),
    ]

    exports = NovelExporter().export_bundle("星海纪元", chapters, rights, tmp_path)

    assert exports.markdown.read_text(encoding="utf-8").startswith("# 星海纪元\n\n## 第一章 启程")
    assert [paragraph.text for paragraph in Document(exports.docx).paragraphs if paragraph.text][
        -1
    ] == "信标在远方亮起。"
    assert exports.epub.read_bytes().startswith(b"PK")
    rights_payload = json.loads(exports.rights.read_text(encoding="utf-8"))
    assert rights_payload["scope"] == "owned"
