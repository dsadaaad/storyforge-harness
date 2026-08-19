from __future__ import annotations

from storyforge.domain.story import ChapterContract, ContinuityIssue, ManuscriptChapter


class ContinuityChecker:
    def check(
        self, chapter: ManuscriptChapter, contract: ChapterContract
    ) -> list[ContinuityIssue]:
        issues: list[ContinuityIssue] = []
        for term in contract.required_terms:
            if term not in chapter.content:
                issues.append(
                    ContinuityIssue(
                        code="missing-required-term",
                        message=f"章节缺少契约要求: {term}",
                        term=term,
                        chapter=chapter.ordinal,
                    )
                )
        for term in contract.forbidden_terms:
            if term in chapter.content:
                issues.append(
                    ContinuityIssue(
                        code="forbidden-term",
                        message=f"章节包含契约禁止内容: {term}",
                        term=term,
                        chapter=chapter.ordinal,
                    )
                )
        return issues
