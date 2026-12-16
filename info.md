# Spotify Lyrics Overlay 2.0

Overlay minimalista de letras para Spotify en Windows 11.

Muestra automáticamente las letras de la canción que estás escuchando, sin ventanas tradicionales ni interfaces visibles.

## 🚀 Inicio

Ejecutar desde Git Bash:

```bash
bash start.bash
```

También podés iniciar directamente desde PowerShell:

```powershell
.\venv\Scripts\python.exe src\main.py
```

## 🎹 Controles y atajos de teclado

Todos los atajos funcionan globalmente mientras la aplicación está ejecutándose.

| Atajo | Acción |
|---|---|
| `CTRL + ALT + LEFT` | Página anterior de letras |
| `CTRL + ALT + RIGHT` | Página siguiente de letras |
| `CTRL + ALT + UP` | Aumentar tamaño de fuente |
| `CTRL + ALT + DOWN` | Reducir tamaño de fuente |
| `CTRL + ALT + O` | Aumentar opacidad |
| `CTRL + ALT + P` | Reducir opacidad |
| `CTRL + ALT + W` | Mover overlay hacia arriba |
| `CTRL + ALT + S` | Mover overlay hacia abajo |
| `CTRL + ALT + A` | Mover overlay hacia la izquierda |
| `CTRL + ALT + D` | Mover overlay hacia la derecha |
| `CTRL + ALT + PLUS` | Aumentar ancho |
| `CTRL + ALT + MINUS` | Reducir ancho |

Las letras sin sincronización se muestran de a tres líneas. Usá las flechas
`CTRL + ALT + LEFT` y `CTRL + ALT + RIGHT` para cambiar de página. Las letras
sincronizadas avanzan automáticamente.

## ⚙️ Configuración

El archivo `settings.json` permite personalizar el overlay.

| Parámetro | Descripción | Valor inicial |
|---|---|---|
| `opacity` | Opacidad de la ventana | `0.92` |
| `font_size` | Tamaño de fuente | `17` |
| `width` | Ancho en píxeles | `950` |
| `height` | Alto en píxeles | `180` |
| `position_x` | Posición horizontal | `null` |
| `position_y` | Distancia desde arriba | `25` |
| `hide_when_paused` | Ocultar al pausar Spotify | `true` |
| `animation` | Activar transiciones | `true` |
| `show_track_footer` | Mostrar nombre, artista y progreso al pie | `true` |
| `wave_animation` | Animar la onda durante la reproducción | `true` |
| `lyric_effect` | Efecto de la línea activa: `glow`, `fade` o `none` | `glow` |
| `footer_spacing` | Separación entre letras y pie de reproducción | `14` |
| `glow_radius` | Intensidad del brillo en las letras | `18` |

Los cambios realizados mediante los atajos se guardan automáticamente.

## 🎵 Funcionamiento

1. El programa se conecta a Spotify.
2. Detecta la canción actual.
3. Obtiene el título y el artista.
4. Busca las letras en LRCLIB.
5. Muestra el resultado en el escritorio.
6. Actualiza el overlay cuando cambia la canción.

### Comportamiento

- Spotify reproduciendo: muestra las letras.
- Spotify pausado: oculta el overlay.
- Cambio de canción: busca las nuevas letras.
- Sin reproducción: oculta el overlay.

## 🛠️ Tecnologías

- Python
- PySide6
- Spotipy
- Spotify Web API
- LRCLIB API
- Requests
- pynput

## 📁 Estructura

```text
SpotifyLyrics/
│
├── src/
│   ├── main.py
│   ├── spotify_client.py
│   ├── lyrics_client.py
│   ├── overlay.py
│   └── config.py
│
├── settings.json
├── .env
├── .gitignore
├── requirements.txt
├── info.md
└── start.bash
```

## ❗ Solución de problemas

**El overlay no aparece**

- Comprobar que Spotify esté reproduciendo.
- Revisar que la autenticación de Spotify sea correcta.
- Comprobar que haya letras disponibles en LRCLIB.

**Los atajos no funcionan**

- Comprobar que `pynput` esté instalado.
- Revisar conflictos con otros programas.
- Reiniciar la aplicación.

**Spotify devuelve un error**

- Comprobar las credenciales del archivo `.env`.
- Verificar la Redirect URI.
- Revisar los permisos de la aplicación de Spotify.

**No se encuentran letras**

- No todas las canciones están disponibles en LRCLIB.
- Comprobar el nombre del artista y la canción.

## 🔐 Seguridad

No compartir ni publicar:

- `.env`
- `.spotify_cache`

Estos archivos contienen credenciales y datos de autenticación.

## 📌 Información

Versión: 2.0

Sistema operativo: Windows 11

Modo: Overlay minimalista

Sincronización: Actualización automática por canción

Formato: Aplicación Python, sin ejecutable `.exe`.
```

<row align="center" gap={2}>
  <icon name="file-text" color="secondary" size="lg"/>
  **info.md**
  <spacer/>
  <button size="sm" variant="outline" onClick={() => GenUI.copy("# Spotify Lyrics Overlay 2.0\n\nVer controles en la documentación proporcionada.")}>
    <icon name="copy" size="xs"/> Copiar referencia
  </button>
</row>