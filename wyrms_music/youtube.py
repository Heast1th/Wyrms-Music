import asyncio
from typing import Any

import yt_dlp

from .tracks import Track

YDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "no_warnings": True,
    "default_search": "ytsearch",
    "socket_timeout": 20,
    "retries": 3,
}


def search_target(query: str) -> str:
    query = query.strip()
    if not query:
        raise ValueError("La búsqueda no puede estar vacía")
    if query.startswith(("https://", "http://")):
        return query
    return f"ytsearch1:{query}"


def _extract(target: str) -> dict[str, Any]:
    with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
        info = ydl.extract_info(target, download=False)
    if not info:
        raise ValueError("No se encontró la canción")
    if "entries" in info:
        entries = [entry for entry in info["entries"] if entry]
        if not entries:
            raise ValueError("No se encontró la canción")
        info = entries[0]
    return info


def track_from_info(info: dict[str, Any], requested_by: str) -> Track:
    url = info.get("webpage_url") or info.get("original_url")
    title = info.get("title")
    if not url or not title:
        raise ValueError("YouTube no devolvió una canción válida")
    duration = info.get("duration")
    return Track(
        title=title,
        url=url,
        duration=int(duration) if duration is not None else None,
        requested_by=requested_by,
    )


async def resolve_track(query: str, requested_by: str) -> Track:
    info = await asyncio.to_thread(_extract, search_target(query))
    return track_from_info(info, requested_by)


async def resolve_stream_url(url: str) -> str:
    info = await asyncio.to_thread(_extract, url)
    stream_url = info.get("url")
    if not stream_url:
        raise ValueError("YouTube no devolvió un stream de audio")
    return stream_url
