from __future__ import annotations

import hashlib
from pathlib import Path

from storyforge.domain.models import ArtifactKind, ArtifactManifest


class ArtifactStore:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def put_bytes(
        self,
        content: bytes,
        kind: ArtifactKind,
        mime_type: str,
        *,
        parent_ids: list[str] | None = None,
    ) -> ArtifactManifest:
        digest = hashlib.sha256(content).hexdigest()
        relative = Path("sha256") / digest[:2] / digest / "payload"
        target = self.root / relative
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        return ArtifactManifest(
            id=f"artifact:{digest}",
            kind=kind,
            mime_type=mime_type,
            sha256=digest,
            uri=relative.as_posix(),
            size_bytes=len(content),
            parent_ids=parent_ids or [],
        )

    def resolve(self, manifest: ArtifactManifest) -> Path:
        target = (self.root / manifest.uri).resolve()
        if self.root not in target.parents:
            raise ValueError("artifact path escapes store root")
        return target

