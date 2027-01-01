from urllib.parse import urlparse

from .tracks import Track
from .youtube import resolve_track


def is_url(value: str) -> bool:
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def is_youtube_url(value: str) -> bool:
    if not is_url(value):
        return False
    hostname = (urlparse(value.strip()).hostname or "").lower()
    return (
        hostname == "youtu.be"
        or hostname == "youtube.com"
        or hostname.endswith(".youtube.com")
    )


def direct_track(url: str, requested_by: str) -> Track:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("La URL de audio no es válida")
    title = parsed.path.rstrip("/").rsplit("/", 1)[-1] or parsed.netloc
    return Track(
        title=title,
        url=url.strip(),
        duration=None,
        requested_by=requested_by,
        kind="stream",
    )


async def resolve_input(query: str, requested_by: str) -> Track:
    query = query.strip()
    if is_url(query) and not is_youtube_url(query):
        return direct_track(query, requested_by)
    return await resolve_track(query, requested_by)
