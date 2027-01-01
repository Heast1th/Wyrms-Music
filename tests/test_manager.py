from types import SimpleNamespace

from wyrms_music.manager import MusicManager
from wyrms_music.tracks import Track


class FakeVoice:
    def __init__(self) -> None:
        self.stopped = False
        self.disconnected = False

    def is_playing(self) -> bool:
        return True

    def is_paused(self) -> bool:
        return False

    def stop(self) -> None:
        self.stopped = True

    async def disconnect(self) -> None:
        self.disconnected = True


async def test_stop_clears_queue_and_disconnects() -> None:
    manager = MusicManager(SimpleNamespace())
    voice = FakeVoice()
    guild = SimpleNamespace(id=1, voice_client=voice)
    state = manager.state_for(guild.id)
    state.queue.add(
        Track(
            title="Song",
            url="https://example.com/watch",
            duration=65,
            requested_by="user",
        )
    )
    state.queue.next()
    state.queue.add(
        Track(
            title="Pending",
            url="https://example.com/pending",
            duration=30,
            requested_by="user",
        )
    )

    await manager.stop(guild)

    assert voice.stopped
    assert voice.disconnected
    assert state.queue.current is None
    assert state.queue.pending() == []
    assert state.player_task is None
