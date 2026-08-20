from storyforge.novel.memory import StoryMemory


def test_story_memory_returns_matching_chapter_after_reopen(tmp_path) -> None:
    path = tmp_path / "memory.db"
    memory = StoryMemory(path)
    memory.remember("chapter", "第一章", "林澈得到月影剑", chapter=1)
    memory.remember("chapter", "第二章", "顾南守住城门", chapter=2)
    memory.close()

    reopened = StoryMemory(path)
    results = reopened.recall("月影剑")

    assert len(results) == 1
    assert results[0].title == "第一章"
    assert results[0].chapter == 1


def test_story_memory_returns_empty_list_for_blank_query(tmp_path) -> None:
    memory = StoryMemory(tmp_path / "memory.db")
    memory.remember("character", "林澈", "主角", chapter=None)

    assert memory.recall("   ") == []


def test_story_memory_indexes_a_thousand_chapter_project_in_one_batch(tmp_path) -> None:
    memory = StoryMemory(tmp_path / "large.db")
    memory.remember_many(
        [
            ("chapter", f"第{chapter}章", f"事件编号{chapter}, 月影剑线索", chapter)
            for chapter in range(1, 1001)
        ]
    )

    results = memory.recall("事件编号997")

    assert results[0].chapter == 997
    assert results[0].title == "第997章"
