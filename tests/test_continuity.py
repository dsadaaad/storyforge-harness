from storyforge.domain.story import ChapterContract, ManuscriptChapter
from storyforge.novel.continuity import ContinuityChecker


def test_continuity_checker_reports_missing_and_forbidden_contract_terms() -> None:
    contract = ChapterContract(
        chapter=4,
        title="密室",
        pov_character="林澈",
        required_terms=["青铜钥匙"],
        forbidden_terms=["顾南复活"],
    )
    chapter = ManuscriptChapter(
        ordinal=4,
        title="第四章 密室",
        content="林澈推开密室。顾南复活后站在门边。",
    )

    issues = ContinuityChecker().check(chapter, contract)

    assert {(issue.code, issue.term) for issue in issues} == {
        ("missing-required-term", "青铜钥匙"),
        ("forbidden-term", "顾南复活"),
    }


def test_continuity_checker_accepts_chapter_that_satisfies_contract() -> None:
    contract = ChapterContract(
        chapter=4,
        title="密室",
        pov_character="林澈",
        required_terms=["青铜钥匙"],
        forbidden_terms=["顾南复活"],
    )
    chapter = ManuscriptChapter(
        ordinal=4,
        title="第四章 密室",
        content="林澈用青铜钥匙打开密室。",
    )

    assert ContinuityChecker().check(chapter, contract) == []
