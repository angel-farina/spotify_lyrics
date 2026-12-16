<!-- Language -->
[English](README.md) · [Español](README-es.md)

# Spotify Lyrics Overlay

Overlay transparente para Windows que muestra letras de Spotify sincronizadas
cuando están disponibles. También muestra el nombre de la canción, el progreso
de reproducción y una onda animada.

## Requisitos

- Windows 10 u 11
- Python 3.10 o posterior
- Una aplicación de Spotify creada en
  [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)

## Instalación

Abrí PowerShell en la carpeta del proyecto y ejecutá:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Editá `.env` y completá `SPOTIFY_CLIENT_ID` y `SPOTIFY_CLIENT_SECRET` con los
valores de tu aplicación de Spotify. En la configuración de esa aplicación,
agregá esta Redirect URI exactamente:

```text
http://127.0.0.1:8888/callback
```

La aplicación solicita el permiso `user-read-currently-playing`. La primera
vez que inicies, Spotify abrirá el navegador para autorizar el acceso.

## Iniciar

Desde PowerShell, en la carpeta del proyecto:

```powershell
.\venv\Scripts\python.exe src\main.py
```

También se puede ejecutar desde Git Bash:

```bash
bash start.bash
```

Dejá Spotify reproduciendo una canción. El overlay se oculta al pausar por
defecto.

## Atajos globales

| Atajo | Acción |
|---|---|
| `CTRL + ALT + LEFT` | Página anterior de letras no sincronizadas |
| `CTRL + ALT + RIGHT` | Página siguiente de letras no sincronizadas |
| `CTRL + ALT + UP` | Aumentar tamaño de fuente |
| `CTRL + ALT + DOWN` | Reducir tamaño de fuente |
| `CTRL + ALT + O` | Aumentar opacidad |
| `CTRL + ALT + P` | Reducir opacidad |
| `CTRL + ALT + W` | Mover el overlay hacia arriba |
| `CTRL + ALT + S` | Mover el overlay hacia abajo |
| `CTRL + ALT + A` | Mover el overlay hacia la izquierda |
| `CTRL + ALT + D` | Mover el overlay hacia la derecha |
| `CTRL + ALT + Q` | Aumentar ancho |
| `CTRL + ALT + E` | Reducir ancho |
| `CTRL + C` | Salir desde la terminal |

Las letras sincronizadas avanzan automáticamente. Las letras sin sincronización
se muestran en páginas de tres líneas.

## Configuración

Las preferencias visuales se guardan en `settings.json`.

| Opción | Descripción |
|---|---|
| `opacity` | Opacidad del overlay |
| `font_size` | Tamaño de letra |
| `width`, `height` | Dimensiones del overlay en píxeles |
| `position_x`, `position_y` | Posición del overlay |
| `monitor` | Índice del monitor donde aparece, empezando por `0` |
| `hide_when_paused` | Ocultar el overlay cuando Spotify está pausado |
| `animation` | Activar las transiciones de aparición y ocultación |
| `show_track_footer` | Mostrar título, artista y progreso |
| `wave_animation` | Animar la onda de progreso |
| `lyric_effect` | Efecto para la línea activa: `glow`, `fade` o `none` |
| `footer_spacing` | Separación entre la letra y el pie de reproducción |
| `glow_radius` | Radio del brillo de la letra activa |

Los atajos de movimiento y tamaño guardan los cambios de posición y ancho.

## Letras

Las letras se buscan en [LRCLIB](https://lrclib.net/). La disponibilidad y la
sincronización dependen de que exista una coincidencia para la canción. Cuando
no hay letras sincronizadas, se intenta mostrar la letra sin sincronización y
se puede navegar con las flechas.

## Solución de problemas

- **No aparece el overlay:** verificá que Spotify esté reproduciendo y que las
  credenciales de `.env` sean válidas.
- **Error de autenticación o callback:** confirmá que la Redirect URI en
  Spotify Developer Dashboard coincida exactamente con la de `.env`. Si
  cambiaste de cuenta o permisos, podés borrar `.spotify_cache` para volver a
  autorizar.
- **No aparecen letras:** no todas las canciones están disponibles en LRCLIB;
  comprobá el título y el artista.
- **Los atajos no responden:** comprobá que `pynput` esté instalado y que no
  haya conflictos con otros atajos globales.

## Seguridad

No compartas ni publiques `.env` ni `.spotify_cache`: contienen credenciales o
datos de autorización. El archivo `.env.example` solo contiene nombres de
variables y valores de ejemplo.
