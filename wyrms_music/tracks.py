from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Track:
    title: str
    url: str
    duration: int | None
    requested_by: str
    kind: str = "youtube"


class TrackQueue:
    def __init__(self) -> None:
        self._items: deque[Track] = deque()
        self.current: Track | None = None

    def add(self, track: Track) -> None:
        self._items.append(track)

    def next(self) -> Track | None:
        self.current = self._items.popleft() if self._items else None
        return self.current

    def finish_current(self) -> None:
        self.current = None

    def clear(self) -> None:
        self._items.clear()
        self.current = None

    def pending(self) -> list[Track]:
        return list(self._items)

    def __len__(self) -> int:
        return len(self._items)


def format_duration(seconds: int | None) -> str:
    if seconds is None:
        return "--:--"
    minutes, remaining_seconds = divmod(max(seconds, 0), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{remaining_seconds:02d}"
    return f"{minutes}:{remaining_seconds:02d}"
