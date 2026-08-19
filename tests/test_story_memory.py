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
