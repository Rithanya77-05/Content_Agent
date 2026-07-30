from __future__ import annotations

from typing import Any


class Context:
    """
    Shared state container passed between agents in a pipeline.
    Behaves like a typed dictionary with explicit get/set semantics.
    """

    def __init__(self, initial: dict[str, Any] | None = None) -> None:
        self._store: dict[str, Any] = dict(initial or {})

    def get(self, key: str, default: Any = None) -> Any:
        return self._store.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._store[key] = value

    def update(self, data: dict[str, Any]) -> None:
        self._store.update(data)

    def copy(self) -> "Context":
        return Context(self._store.copy())

    def to_dict(self) -> dict[str, Any]:
        return self._store.copy()

    def __contains__(self, key: str) -> bool:
        return key in self._store

    def __repr__(self) -> str:
        return f"Context({self._store})"
