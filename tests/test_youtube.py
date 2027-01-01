import base64
import gzip
import os
import stat
from pathlib import Path

import pytest

from wyrms_music.youtube import (
    _cookie_file_from_env,
    _encoded_cookies_from_env,
    cookies_configured,
    decode_cookies_b64,
    search_target,
    track_from_info,
)

COOKIE_CONTENT = (
    "# Netscape HTTP Cookie File\n"
    "#HttpOnly_.youtube.com\tTRUE\t/\tTRUE\t2147483647\tSID\tdummy\n"
)


def encode_cookies(content: str) -> str:
    return base64.b64encode(content.encode("utf-8")).decode("ascii")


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


def test_decode_cookies_b64() -> None:
    assert decode_cookies_b64(encode_cookies(COOKIE_CONTENT)) == COOKIE_CONTENT


def test_decode_cookies_b64_gzip() -> None:
    compressed = gzip.compress(COOKIE_CONTENT.encode("utf-8"))
    encoded = base64.b64encode(compressed).decode("ascii")

    assert decode_cookies_b64(encoded) == COOKIE_CONTENT


def test_encoded_cookies_from_env_chunks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    encoded = encode_cookies(COOKIE_CONTENT)
    midpoint = len(encoded) // 2
    monkeypatch.delenv("YOUTUBE_COOKIES_B64", raising=False)
    monkeypatch.setenv("YOUTUBE_COOKIES_B64_1", encoded[:midpoint])
    monkeypatch.setenv("YOUTUBE_COOKIES_B64_2", encoded[midpoint:])

    assert _encoded_cookies_from_env() == encoded
    assert cookies_configured()


def test_decode_cookies_b64_rejects_invalid_value() -> None:
    with pytest.raises(ValueError):
        decode_cookies_b64("not-valid-base64!")


def test_cookie_file_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("YOUTUBE_COOKIES_B64", encode_cookies(COOKIE_CONTENT))
    path = _cookie_file_from_env()
    assert path is not None
    try:
        assert Path(path).read_text(encoding="utf-8") == COOKIE_CONTENT
        assert stat.S_IMODE(os.stat(path).st_mode) == 0o600
    finally:
        os.unlink(path)


def test_cookie_file_from_env_without_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("YOUTUBE_COOKIES_B64", raising=False)
    assert _cookie_file_from_env() is None
