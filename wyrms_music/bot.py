import logging
import os

import discord
from discord import app_commands
from discord.ext import commands

from .manager import MusicManager
from .sources import resolve_input
from .tracks import format_duration
from .youtube import cookies_configured

log = logging.getLogger(__name__)


class WyrmsBot(commands.Bot):
    async def setup_hook(self) -> None:
        await self.tree.sync()

    async def on_ready(self) -> None:
        log.info("Logged in as %s", self.user)


intents = discord.Intents.default()
intents.voice_states = True
bot = WyrmsBot(
    command_prefix="!",
    intents=intents,
    help_command=None,
)
manager = MusicManager(bot)


@bot.tree.command(name="play", description="Reproduce YouTube, audio directo o radio")
@app_commands.describe(
    query="Búsqueda de YouTube, URL de YouTube, audio directo o radio"
)
async def play(interaction: discord.Interaction, query: str) -> None:
    if interaction.guild is None:
        await interaction.response.send_message(
            "Usa este comando en un servidor.", ephemeral=True
        )
        return
    voice_state = getattr(interaction.user, "voice", None)
    if voice_state is None or voice_state.channel is None:
        await interaction.response.send_message(
            "Debes estar en un canal de voz.", ephemeral=True
        )
        return
    await interaction.response.defer(thinking=True)
    try:
        track = await resolve_input(query, interaction.user.display_name)
    except Exception:
        log.exception("Could not resolve play input")
        await interaction.followup.send(
            "No pude obtener la fuente. Prueba con una búsqueda de YouTube o un enlace directo de audio/radio.",
            ephemeral=True,
        )
        return
    try:
        voice = interaction.guild.voice_client
        if voice is None:
            await voice_state.channel.connect()
        elif voice.channel != voice_state.channel:
            await interaction.followup.send(
                "Ya estoy reproduciendo en otro canal de voz.", ephemeral=True
            )
            return
        await manager.add_track(interaction.guild, track, interaction.channel)
        await interaction.followup.send(f"🎵 **{track.title}** añadido a la cola.")
    except Exception:
        log.exception("Play command failed")
        await interaction.followup.send(
            "No pude reproducir esa fuente. Revisa la URL o los logs.",
            ephemeral=True,
        )


@bot.tree.command(name="pause", description="Pausa la reproducción actual")
async def pause(interaction: discord.Interaction) -> None:
    if interaction.guild is None:
        await interaction.response.send_message(
            "Usa este comando en un servidor.", ephemeral=True
        )
        return
    voice = interaction.guild.voice_client
    if voice is None or not voice.is_playing():
        await interaction.response.send_message(
            "No hay nada reproduciéndose.", ephemeral=True
        )
        return
    voice.pause()
    await interaction.response.send_message("Reproducción pausada.")


@bot.tree.command(name="resume", description="Reanuda la reproducción pausada")
async def resume(interaction: discord.Interaction) -> None:
    if interaction.guild is None:
        await interaction.response.send_message(
            "Usa este comando en un servidor.", ephemeral=True
        )
        return
    voice = interaction.guild.voice_client
    if voice is None or not voice.is_paused():
        await interaction.response.send_message("No hay nada pausado.", ephemeral=True)
        return
    voice.resume()
    await interaction.response.send_message("Reproducción reanudada.")


@bot.tree.command(name="skip", description="Salta la canción actual")
async def skip(interaction: discord.Interaction) -> None:
    if interaction.guild is None:
        await interaction.response.send_message(
            "Usa este comando en un servidor.", ephemeral=True
        )
        return
    voice = interaction.guild.voice_client
    if voice is None or not (voice.is_playing() or voice.is_paused()):
        await interaction.response.send_message(
            "No hay nada reproduciéndose.", ephemeral=True
        )
        return
    voice.stop()
    await interaction.response.send_message("Canción saltada.")


@bot.tree.command(name="queue", description="Muestra la canción actual y la cola")
async def queue(interaction: discord.Interaction) -> None:
    if interaction.guild is None:
        await interaction.response.send_message(
            "Usa este comando en un servidor.", ephemeral=True
        )
        return
    current, pending = manager.snapshot(interaction.guild.id)
    if current is None and not pending:
        await interaction.response.send_message("La cola está vacía.")
        return
    lines = []
    if current is not None:
        lines.append(
            f"**Ahora:** {current.title} (`{format_duration(current.duration)}`)"
        )
    if pending:
        lines.append("**En cola:**")
        for index, track in enumerate(pending[:10], start=1):
            lines.append(
                f"{index}. {track.title} (`{format_duration(track.duration)}`)"
            )
        if len(pending) > 10:
            lines.append(f"... y {len(pending) - 10} más")
    await interaction.response.send_message("\n".join(lines))


@bot.tree.command(name="stop", description="Detiene la reproducción y vacía la cola")
async def stop(interaction: discord.Interaction) -> None:
    if interaction.guild is None:
        await interaction.response.send_message(
            "Usa este comando en un servidor.", ephemeral=True
        )
        return
    await manager.stop(interaction.guild)
    await interaction.response.send_message(
        "Reproducción detenida, cola vaciada y canal de voz liberado."
    )


def main() -> None:
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN no está configurada")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if not cookies_configured():
        log.warning(
            "Configura YOUTUBE_COOKIES_B64 o YOUTUBE_COOKIES_B64_1, _2, ...; YouTube puede requerir cookies"
        )
    bot.run(token, reconnect=True)
