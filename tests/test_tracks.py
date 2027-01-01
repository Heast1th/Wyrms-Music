from wyrms_music.tracks import Track, TrackQueue, format_duration


def make_track(title: str = "Song") -> Track:
    return Track(
        title=title,
        url="https://example.com/watch",
        duration=65,
        requested_by="user",
    )


def test_queue_add_next_and_finish() -> None:
    queue = TrackQueue()
    first = make_track("First")
    second = make_track("Second")
    queue.add(first)
    queue.add(second)

    assert len(queue) == 2
    assert queue.next() == first
    assert queue.current == first
    queue.finish_current()
    assert queue.current is None
    assert queue.next() == second
    assert queue.next() is None
    assert queue.current is None


def test_queue_clear() -> None:
    queue = TrackQueue()
    queue.add(make_track())
    queue.next()
    queue.add(make_track("Pending"))

    queue.clear()

    assert queue.current is None
    assert queue.pending() == []
    assert len(queue) == 0


def test_format_duration() -> None:
    assert format_duration(None) == "--:--"
    assert format_duration(65) == "1:05"
    assert format_duration(3661) == "1:01:01"
