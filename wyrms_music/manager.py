import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass, field

import discord

from .tracks import Track, TrackQueue
from .youtube import resolve_stream_url

log = logging.getLogger(__name__)


def after_playback(
    guild_id: int,
    loop: asyncio.AbstractEventLoop,
    done: asyncio.Event,
) -> Callable[[Exception | None], None]:
    def after(error: Exception | None) -> None:
        if error:
            log.error("Playback error in guild %s: %s", guild_id, error)
        loop.call_soon_threadsafe(done.set)

    return after


@dataclass
class GuildState:
    queue: TrackQueue = field(default_factory=TrackQueue)
    player_task: asyncio.Task | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    stopping: bool = False


class MusicManager:
    def __init__(self, bot: discord.Client) -> None:
        self.bot = bot
        self.states: dict[int, GuildState] = {}

    def state_for(self, guild_id: int) -> GuildState:
        return self.states.setdefault(guild_id, GuildState())

    def snapshot(self, guild_id: int) -> tuple[Track | None, list[Track]]:
        state = self.state_for(guild_id)
        return state.queue.current, state.queue.pending()

    async def add_track(
        self,
        guild: discord.Guild,
        track: Track,
        text_channel: discord.abc.Messageable,
    ) -> None:
        state = self.state_for(guild.id)
        async with state.lock:
            state.stopping = False
            state.queue.add(track)
            if state.player_task is None or state.player_task.done():
                state.player_task = asyncio.create_task(
                    self._play_next(guild, state, text_channel)
                )

    async def _play_next(
        self,
        guild: discord.Guild,
        state: GuildState,
        text_channel: discord.abc.Messageable,
    ) -> None:
        try:
            while True:
                async with state.lock:
                    if state.stopping:
                        return
                    track = state.queue.next()
                    if track is None:
                        return
                voice = guild.voice_client
                if voice is None or not voice.is_connected():
                    return
                try:
                    stream_url = (
                        await resolve_stream_url(track.url)
                        if track.kind == "youtube"
                        else track.url
                    )
                    done = asyncio.Event()
                    loop = asyncio.get_running_loop()
                    source = discord.FFmpegPCMAudio(
                        stream_url,
                        before_options=(
                            "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5"
                        ),
                        options="-vn",
                    )
                    voice.play(
                        source,
                        after=after_playback(guild.id, loop, done),
                    )
                except Exception:
                    log.exception("Could not play track in guild %s", guild.id)
                    try:
                        await text_channel.send(
                            f"No pude reproducir **{track.title}**. Revisa los logs."
                        )
                    except Exception:
                        log.exception(
                            "Could not report playback error in guild %s", guild.id
                        )
                    async with state.lock:
                        state.queue.finish_current()
                    continue
                await done.wait()
                async with state.lock:
                    state.queue.finish_current()
                    if state.stopping:
                        return
        finally:
            async with state.lock:
                if state.player_task is asyncio.current_task():
                    state.player_task = None
                    state.queue.finish_current()

    async def stop(self, guild: discord.Guild) -> None:
        state = self.state_for(guild.id)
        async with state.lock:
            state.stopping = True
            state.queue.clear()
            task = state.player_task
        voice = guild.voice_client
        if voice is not None:
            if voice.is_playing() or voice.is_paused():
                voice.stop()
            await voice.disconnect()
        if task is not None:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        async with state.lock:
            if state.player_task is task:
                state.player_task = None
            state.stopping = False
