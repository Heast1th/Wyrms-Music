# Wyrms Music

Bot de Discord para reproducir música de YouTube desde un VPS siempre activo.

## Comandos

- `/play <búsqueda o URL>`: añade una canción de YouTube a la cola.
- `/pause`: pausa la canción actual.
- `/resume`: reanuda la canción pausada.
- `/skip`: salta la canción actual.
- `/queue`: muestra la canción actual y hasta diez canciones pendientes.
- `/stop`: detiene la reproducción, vacía la cola y desconecta el canal de voz.

El bot permanece conectado a Discord aunque no reproduzca audio. `/stop` solo libera el canal de voz.

## Desarrollo local

Requisitos: Python 3.12, `uv`, FFmpeg y libopus.

1. Copia `.env.example` como `.env` y añade el token del bot.
2. Instala las dependencias con `uv sync --dev`.
3. Ejecuta las pruebas con `uv run pytest`.
4. Inicia el bot con `uv run wyrms-music`.

No subas `.env` ni compartas el token del bot.

## Despliegue en un VPS

1. Instala Docker Engine y el plugin de Docker Compose en el VPS.
2. Crea el directorio y el archivo de entorno:

   ```bash
   ssh usuario@tu-servidor
   mkdir -p ~/wyrms-music
   cd ~/wyrms-music
   nano .env
   ```

   Añade esta línea con el token real:

   ```text
   DISCORD_TOKEN=tu_token
   ```

3. En GitHub, abre **Settings → Secrets and variables → Actions → Repository secrets** y crea estos secretos:

   - `DISCORD_TOKEN`: token del bot de Discord.
   - `VPS_HOST`: IP o dominio del VPS.
   - `VPS_SSH_USER`: usuario SSH con permiso para usar Docker.
   - `VPS_SSH_PRIVATE_KEY`: clave privada SSH del usuario.
   - `VPS_SSH_KNOWN_HOSTS`: clave pública del host en formato `known_hosts`.

   Para obtener la clave del host, puedes ejecutar `ssh-keyscan -t ed25519 tu-servidor` y verificar la huella con tu proveedor antes de guardarla.

4. Cada push o merge en `main` ejecuta `.github/workflows/deploy.yml`. El workflow copia el commit a `~/wyrms-music`, conserva `.env`, construye la imagen y arranca el contenedor.
5. Comprueba el estado con:

   ```bash
   ssh usuario@tu-servidor 'cd ~/wyrms-music && docker compose ps && docker compose logs --tail=100'
   ```

## Seguridad y límites

- No subas tokens, claves privadas ni archivos `.env` al repositorio.
- El workflow verifica la clave del host SSH; no desactiva esa comprobación.
- El uso de YouTube está sujeto a sus condiciones y a los derechos de autor.
- Ejecuta una sola instancia del bot por servidor de Discord.
