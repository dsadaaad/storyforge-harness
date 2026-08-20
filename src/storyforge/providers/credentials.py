from __future__ import annotations

from typing import Protocol

import keyring
from keyring.errors import KeyringError


class KeyringBackend(Protocol):
    def set_password(self, service: str, username: str, password: str) -> None: ...

    def get_password(self, service: str, username: str) -> str | None: ...

    def delete_password(self, service: str, username: str) -> None: ...


class CredentialStore:
    """Small boundary around the OS credential vault; secrets are never serialized."""

    def __init__(
        self,
        *,
        backend: KeyringBackend = keyring,
        service: str = "storyforge-harness",
    ) -> None:
        self._backend = backend
        self._service = service

    def set(self, provider_id: str, secret: str) -> None:
        if not secret:
            raise ValueError("secret cannot be empty")
        self._backend.set_password(self._service, provider_id, secret)

    def get(self, provider_id: str) -> str | None:
        try:
            return self._backend.get_password(self._service, provider_id)
        except KeyringError:
            return None

    def delete(self, provider_id: str) -> None:
        self._backend.delete_password(self._service, provider_id)

    def describe(self, provider_id: str) -> dict[str, bool]:
        return {"configured": self.get(provider_id) is not None}

    def __repr__(self) -> str:
        return f"CredentialStore(service={self._service!r})"
