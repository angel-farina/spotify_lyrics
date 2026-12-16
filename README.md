<!-- Lenguaje -->
[English](README.md) · [Español](README-es.md)

# Spotify Lyrics Overlay

A transparent Windows overlay that displays synchronized Spotify lyrics
when available. It also shows the song title, playback progress, and an
animated waveform.

## Requirements

- Windows 10 or 11
- Python 3.10 or later
- A Spotify application created in the
  [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)

## Installation

Open PowerShell in the project folder and run:

```powershell
py -m venv venv
.\\venv\\Scripts\\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and fill in `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` with
the values from your Spotify application. In that application's settings,
add this exact Redirect URI:

```text
http://127.0.0.1:8888/callback
```

The application requests the `user-read-currently-playing` permission. The
first time you start it, Spotify will open your browser so you can authorize
access.

## Starting the Application

From PowerShell, in the project folder:

```powershell
.\\venv\\Scripts\\python.exe src\\main.py
```

You can also run it from Git Bash:

```bash
bash start.bash
```

Keep Spotify playing a song. By default, the overlay is hidden when playback
is paused.

## Global Shortcuts

| Shortcut | Action |
|---|---|
| `CTRL + ALT + LEFT` | Previous page of unsynchronized lyrics |
| `CTRL + ALT + RIGHT` | Next page of unsynchronized lyrics |
| `CTRL + ALT + UP` | Increase font size |
| `CTRL + ALT + DOWN` | Decrease font size |
| `CTRL + ALT + O` | Increase opacity |
| `CTRL + ALT + P` | Decrease opacity |
| `CTRL + ALT + W` | Move the overlay up |
| `CTRL + ALT + S` | Move the overlay down |
| `CTRL + ALT + A` | Move the overlay left |
| `CTRL + ALT + D` | Move the overlay right |
| `CTRL + ALT + Q` | Increase width |
| `CTRL + ALT + E` | Decrease width |
| `CTRL + C` | Exit from the terminal |

Synchronized lyrics advance automatically. Unsynchronized lyrics are displayed
in pages of three lines.

## Configuration

Visual preferences are saved in `settings.json`.

| Option | Description |
|---|---|
| `opacity` | Overlay opacity |
| `font_size` | Font size |
| `width`, `height` | Overlay dimensions in pixels |
| `position_x`, `position_y` | Overlay position |
| `monitor` | Index of the monitor where the overlay appears, starting at `0` |
| `hide_when_paused` | Hide the overlay when Spotify is paused |
| `animation` | Enable show and hide transitions |
| `show_track_footer` | Show the title, artist, and playback progress |
| `wave_animation` | Animate the progress waveform |
| `lyric_effect` | Effect for the active line: `glow`, `fade`, or `none` |
| `footer_spacing` | Space between the lyrics and the playback footer |
| `glow_radius` | Glow radius for the active lyric line |

The movement and resizing shortcuts save changes to the overlay's position and
width.

## Lyrics

Lyrics are retrieved from [LRCLIB](https://lrclib.net/). Availability and
synchronization depend on whether a match for the song exists. If synchronized
lyrics are unavailable, the application attempts to display unsynchronized
lyrics, which you can navigate using the arrow keys.

## Troubleshooting

- **The overlay does not appear:** Make sure Spotify is playing and that the
  credentials in `.env` are valid.
- **Authentication or callback error:** Make sure the Redirect URI in the
  Spotify Developer Dashboard matches the one above exactly. If you changed
  accounts or permissions, you can delete `.spotify_cache` to authorize again.
- **Lyrics do not appear:** Not every song is available on LRCLIB; check the
  song title and artist.
- **Shortcuts do not respond:** Make sure `pynput` is installed and that there
  are no conflicts with other global shortcuts.

## Security

Do not share or publish `.env` or `.spotify_cache`: they contain credentials or
authorization data. The `.env.example` file contains only variable names and
example values.
