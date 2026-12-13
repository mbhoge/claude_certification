from __future__ import annotations

from session_management_strategies.models import SessionRecord


class InMemorySessionStore:
    def __init__(self) -> None:
        self._sessions_by_name: dict[str, SessionRecord] = {}

    def create_named_session(self, name: str) -> SessionRecord:
        session = SessionRecord(name=name)
        self._sessions_by_name[name] = session
        return session

    def resume(self, name: str) -> SessionRecord:
        try:
            return self._sessions_by_name[name]
        except KeyError as exc:
            raise KeyError(f"unknown session name: {name}") from exc

    def has_session(self, name: str) -> bool:
        return name in self._sessions_by_name
