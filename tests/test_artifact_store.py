from storyforge.artifacts.store import ArtifactStore
from storyforge.domain.models import ArtifactKind


def test_artifact_store_deduplicates_identical_content(tmp_path) -> None:
    store = ArtifactStore(tmp_path)

    first = store.put_bytes(b"same manuscript", ArtifactKind.MANUSCRIPT, "text/markdown")
    second = store.put_bytes(b"same manuscript", ArtifactKind.MANUSCRIPT, "text/markdown")

    assert first.id == second.id
    assert first.sha256 == "3b4b1493169d07376103e9a61aba66152d1b28bc848be1a11bdcc175806168cb"
    assert store.resolve(first).read_bytes() == b"same manuscript"
    assert len(list(tmp_path.rglob("payload"))) == 1


def test_artifact_manifest_records_parent_lineage(tmp_path) -> None:
    store = ArtifactStore(tmp_path)
    source = store.put_bytes(b"chapter", ArtifactKind.MANUSCRIPT, "text/plain")

    derived = store.put_bytes(
        b"screenplay",
        ArtifactKind.SCREENPLAY,
        "text/plain",
        parent_ids=[source.id],
    )

    assert derived.parent_ids == [source.id]
