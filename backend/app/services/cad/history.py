from collections import deque

from app.config import settings


class HistoryEntry:
    def __init__(self, prompt: str, code: str, stl_path: str = None, error: str = None):
        self.prompt = prompt
        self.code = code
        self.stl_path = stl_path
        self.error = error


class CadHistory:
    def __init__(self):
        self._entries: deque[HistoryEntry] = deque(maxlen=settings.max_history)
        self._index = -1

    def push(self, entry: HistoryEntry):
        if self._index < len(self._entries) - 1:
            self._entries = deque(list(self._entries)[: self._index + 1], maxlen=settings.max_history)
        self._entries.append(entry)
        self._index = len(self._entries) - 1

    def undo(self) -> HistoryEntry | None:
        if self._index > 0:
            self._index -= 1
            return self._entries[self._index]
        return None

    def redo(self) -> HistoryEntry | None:
        if self._index < len(self._entries) - 1:
            self._index += 1
            return self._entries[self._index]
        return None

    def current(self) -> HistoryEntry | None:
        if 0 <= self._index < len(self._entries):
            return self._entries[self._index]
        return None

    def clear(self):
        self._entries.clear()
        self._index = -1

    @property
    def entries(self) -> list[HistoryEntry]:
        return list(self._entries)
