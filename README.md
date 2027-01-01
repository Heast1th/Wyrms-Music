# Wyrms Music

Bot de Discord para reproducir música de YouTube, desplegado gratuitamente en FadeHost.

## Comandos

- `/play <búsqueda o URL>`: añade una canción de YouTube a la cola.
- `/pause`: pausa la canción actual.
- `/resume`: reanuda la canción pausada.
- `/skip`: salta la canción actual.
- `/queue`: muestra la canción actual y hasta diez canciones pendientes.
- `/stop`: detiene la reproducción, vacía la cola y desconecta el canal de voz.

El bot permanece conectado a Discord aunque no reproduzca audio. `/stop` solo libera el canal de voz.

## Desarrollo local

Requisitos: Python 3.12 o superior, `uv`, FFmpeg y libopus.

1. Copia `.env.example` como `.env` y añade el token del bot.
2. Instala las dependencias con `uv sync --dev`.
3. Ejecuta las pruebas con `uv run pytest`.
4. Inicia el bot con `uv run python bot.py` o `uv run wyrms-music`.

No subas `.env` ni compartas el token del bot.

## Despliegue gratuito en FadeHost

1. Crea una cuenta en [FadeHost](https://fadehost.com/discord-bot-hosting/python/) con un email verificado. Según su página, el plan gratuito no requiere tarjeta.
2. Elige **Host a bot** y conecta tu repositorio de GitHub `Heast1th/Wyrms-Music`.
3. Selecciona la rama `main`.
4. En las variables de entorno, añade `DISCORD_TOKEN` con el token del bot de Discord. No lo escribas en el código ni lo compartas en esta conversación.
5. Pulsa **Deploy**. FadeHost detecta Python desde `requirements.txt` y ejecuta `bot.py`.
6. Observa la consola en vivo para confirmar que el bot inicia sesión. Cada push en `main` redepliega el bot.

## Configuración de Discord

1. Crea la aplicación en [Discord Developer Portal](https://discord.com/developers/applications).
2. En **Bot**, copia el token y guárdalo en FadeHost como `DISCORD_TOKEN`.
3. En **OAuth2 → URL Generator**, selecciona los scopes `bot` y `applications.commands`.
4. Asigna permisos como **Connect**, **Speak**, **Send Messages**, **Embed Links**, **Read Message History** y **Use Slash Commands**.
5. Invita el bot a tu servidor de pruebas con el enlace generado.

## Seguridad y límites

- No subas tokens ni archivos `.env` al repositorio.
- El plan gratuito de FadeHost tiene límites de memoria, CPU, disco y tráfico; la música puede consumir más recursos que un bot utilitario.
- YouTube puede bloquear las IP de algunos proveedores de hosting.
- El uso de YouTube está sujeto a sus condiciones y a los derechos de autor.
- Ejecuta una sola instancia del bot por servidor de Discord.
