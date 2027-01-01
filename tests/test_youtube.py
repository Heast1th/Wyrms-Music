import pytest

from wyrms_music.youtube import search_target, track_from_info


def test_search_target_uses_youtube_search() -> None:
    assert search_target("  lofi hip hop  ") == "ytsearch1:lofi hip hop"


def test_search_target_accepts_url() -> None:
    url = "https://www.youtube.com/watch?v=example"
    assert search_target(url) == url


def test_search_target_rejects_empty_query() -> None:
    with pytest.raises(ValueError):
        search_target("   ")


def test_track_from_info() -> None:
    track = track_from_info(
        {
            "title": "Song",
            "webpage_url": "https://www.youtube.com/watch?v=example",
            "duration": 65,
        },
        "user",
    )

    assert track.title == "Song"
    assert track.url == "https://www.youtube.com/watch?v=example"
    assert track.duration == 65
    assert track.requested_by == "user"
