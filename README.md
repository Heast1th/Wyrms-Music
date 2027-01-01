# Wyrms Music

Bot de Discord para reproducir música de YouTube, audio directo y radio, desplegado gratuitamente en FadeHost.

## Comandos

- `/play <búsqueda, URL de YouTube, audio directo o radio>`: añade una fuente a la cola.
- `/pause`: pausa la canción actual.
- `/resume`: reanuda la canción pausada.
- `/skip`: salta la canción actual.
- `/queue`: muestra la fuente actual y hasta diez fuentes pendientes.
- `/stop`: detiene la reproducción, vacía la cola y desconecta el canal de voz.

El bot permanece conectado a Discord aunque no reproduzca audio. `/stop` solo libera el canal de voz. Para entrar a un canal de voz, usa `/play` mientras estás dentro de él.

## Fuentes de reproducción

- Búsqueda de YouTube: `/play lofi hip hop`.
- URL de YouTube: `/play https://www.youtube.com/watch?v=...`.
- Audio directo: `/play https://example.com/cancion.mp3`.
- Radio o stream: `/play https://example.com/stream`.

Si YouTube falla, puedes usar un enlace directo de audio o radio. No se puede garantizar que YouTube siempre acepte la reproducción desde un hosting.

## Desarrollo local

Requisitos: Python 3.12 o superior, `uv`, FFmpeg y libopus.

1. Copia `.env.example` como `.env` y añade el token del bot.
2. Instala las dependencias con `uv sync --dev`.
3. Ejecuta las pruebas con `uv run pytest`.
4. Inicia el bot con `uv run python bot.py` o `uv run wyrms-music`.

No subas `.env` ni compartas tokens o cookies.

## Despliegue gratuito en FadeHost

1. Crea una cuenta en [FadeHost](https://fadehost.com/discord-bot-hosting/python/) con un email verificado. Según su página, el plan gratuito no requiere tarjeta.
2. Elige **Host a bot** y conecta tu repositorio de GitHub `Heast1th/Wyrms-Music`.
3. Selecciona la rama `main`.
4. En las variables de entorno, añade `DISCORD_TOKEN` con el token del bot de Discord. No lo escribas en el código ni lo compartas en esta conversación.
5. Pulsa **Deploy**. FadeHost detecta Python desde `requirements.txt` y ejecuta `bot.py` (el plan free tiene limite de 3 por dia).
6. Observa la consola en vivo para confirmar que el bot inicia sesión. Cada push en `main` redepliega el bot.

## YouTube con cookies en FadeHost

YouTube puede pedir inicio de sesión cuando el bot se ejecuta desde IPs de hosting. Para configurarlo:

1. Exporta las cookies de tu propia cuenta de YouTube en formato Netscape como `cookies.txt`, usando la [guía de cookies de yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies) o una extensión de navegador de confianza. No uses servicios online para exportarlas.
2. Como FadeHost limita las variables a 2000 caracteres, comprime las cookies antes de codificarlas en base64. En Windows PowerShell, ejecuta:

   ```powershell
   $path = "C:\Users\Kuser\cookies.txt";
   $bytes = [IO.File]::ReadAllBytes($path);
   $ms = [IO.MemoryStream]::new();
   $gzip = [IO.Compression.GzipStream]::new($ms, [IO.Compression.CompressionMode]::Compress);
   $gzip.Write($bytes, 0, $bytes.Length);
   $gzip.Dispose();
   $base64 = [Convert]::ToBase64String($ms.ToArray());
   $base64 | Set-Clipboard;
   $null
   ```

   Si usas otra ruta, cámbiala. El comando copia el base64 comprimido al portapapeles sin mostrarlo. En macOS puedes usar `gzip -c cookies.txt | base64 | tr -d '\n' | pbcopy`; en Linux, `gzip -c cookies.txt | base64 -w 0 | xclip -selection clipboard`.
3. En FadeHost, abre **Settings → Environment variables** y añade `YOUTUBE_COOKIES_B64` con el valor copiado directamente allí. **No lo pegues en este chat ni en GitHub.** El bot detecta automáticamente si el base64 está comprimido; también acepta base64 normal si mide menos de 2000 caracteres.
4. Pulsa **Redeploy** y revisa la consola.

Si el base64 supera 2000 caracteres, divídelo en fragmentos y crea variables `YOUTUBE_COOKIES_B64_1`, `YOUTUBE_COOKIES_B64_2`, etc., cada una con menos de 2000 caracteres. Elimina el valor de `YOUTUBE_COOKIES_B64` para que el bot use los fragmentos; los concatena en orden antes de decodificar y, si corresponde, descomprimir.

El bot decodifica y, si corresponde, descomprime las cookies en un archivo temporal con permisos `600`, y lo elimina después de cada extracción. Elimina también los archivos locales `cookies.txt` y `cookies.b64` cuando termines.

## Configuración de Discord

1. Crea la aplicación en [Discord Developer Portal](https://discord.com/developers/applications).
2. En **Bot**, copia el token y guárdalo en FadeHost como `DISCORD_TOKEN`.
3. En **OAuth2 → URL Generator**, selecciona los scopes `bot` y `applications.commands`.
4. Asigna permisos como **Connect**, **Speak**, **Send Messages**, **Embed Links**, **Read Message History** y **Use Slash Commands**.
5. Invita el bot a tu servidor de pruebas con el enlace generado.

## Seguridad y límites

- No subas tokens, cookies ni archivos `.env` al repositorio.
- Usa cookies de tu propia cuenta y elimínalas localmente cuando termines.
- El plan gratuito de FadeHost tiene límites de memoria, CPU, disco y tráfico; la música puede consumir más recursos que un bot utilitario.
- YouTube puede bloquear las IP de algunos proveedores de hosting incluso con cookies.
- El uso de YouTube, audio directo y radio está sujeto a las condiciones de cada fuente y a los derechos de autor.
- Ejecuta una sola instancia del bot por servidor de Discord.
