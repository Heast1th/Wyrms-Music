import asyncio
import base64
import binascii
import gzip
import os
import tempfile
import zlib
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


def decode_cookies_b64(encoded: str) -> str:
    try:
        decoded = base64.b64decode("".join(encoded.split()), validate=True)
    except binascii.Error as exc:
        raise ValueError("YOUTUBE_COOKIES_B64 no es válido") from exc
    if decoded.startswith(b"\x1f\x8b"):
        try:
            decoded = gzip.decompress(decoded)
        except (OSError, EOFError, zlib.error) as exc:
            raise ValueError("YOUTUBE_COOKIES_B64 comprimido no es válido") from exc
    try:
        return decoded.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("YOUTUBE_COOKIES_B64 no contiene texto válido") from exc


def _encoded_cookies_from_env() -> str | None:
    single = os.environ.get("YOUTUBE_COOKIES_B64")
    if single:
        return single
    prefix = "YOUTUBE_COOKIES_B64_"
    chunks = []
    for key, value in os.environ.items():
        if not key.startswith(prefix):
            continue
        suffix = key[len(prefix) :]
        if suffix.isdigit() and value:
            chunks.append((int(suffix), value))
    if not chunks:
        return None
    return "".join(value for _, value in sorted(chunks))


def cookies_configured() -> bool:
    return _encoded_cookies_from_env() is not None


def _cookie_file_from_env() -> str | None:
    encoded = _encoded_cookies_from_env()
    if not encoded:
        return None
    content = decode_cookies_b64(encoded)
    if not content.strip():
        raise ValueError("YOUTUBE_COOKIES_B64 está vacío")
    if not content.endswith("\n"):
        content += "\n"
    fd, path = tempfile.mkstemp(prefix="wyrms-cookies-", suffix=".txt")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
        os.chmod(path, 0o600)
    except Exception:
        os.unlink(path)
        raise
    return path


def _extract(target: str) -> dict[str, Any]:
    cookie_path = _cookie_file_from_env()
    options = dict(YDL_OPTIONS)
    if cookie_path:
        options["cookiefile"] = cookie_path
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(target, download=False)
    finally:
        if cookie_path:
            try:
                os.unlink(cookie_path)
            except FileNotFoundError:
                pass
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
