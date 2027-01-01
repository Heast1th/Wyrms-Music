from wyrms_music.sources import direct_track, is_url, is_youtube_url, resolve_input


def test_is_url() -> None:
    assert is_url("https://example.com/radio")
    assert not is_url("lofi hip hop")


def test_is_youtube_url() -> None:
    assert is_youtube_url("https://www.youtube.com/watch?v=example")
    assert is_youtube_url("https://youtu.be/example")
    assert not is_youtube_url("https://example.com/song.mp3")


def test_direct_track() -> None:
    track = direct_track("https://example.com/song.mp3", "user")

    assert track.title == "song.mp3"
    assert track.url == "https://example.com/song.mp3"
    assert track.duration is None
    assert track.kind == "stream"


async def test_resolve_input_uses_direct_stream_for_other_urls() -> None:
    track = await resolve_input("https://example.com/radio", "user")

    assert track.kind == "stream"
    assert track.url == "https://example.com/radio"
