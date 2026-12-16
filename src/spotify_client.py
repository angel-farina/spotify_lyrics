import spotipy

from spotipy.oauth2 import SpotifyOAuth

from config import (
    SPOTIFY_CLIENT_ID,
    SPOTIFY_CLIENT_SECRET,
    SPOTIFY_REDIRECT_URI,
    SPOTIFY_SCOPE
)


class SpotifyClient:

    def __init__(self):

        if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
            raise RuntimeError(
                "Faltan las credenciales de Spotify en .env"
            )

        auth = SpotifyOAuth(
            client_id=SPOTIFY_CLIENT_ID,
            client_secret=SPOTIFY_CLIENT_SECRET,
            redirect_uri=SPOTIFY_REDIRECT_URI,
            scope=SPOTIFY_SCOPE,
            cache_path=".spotify_cache",
            open_browser=True
        )

        self.spotify = spotipy.Spotify(
            auth_manager=auth,
            requests_timeout=10,
            retries=2
        )

    def get_current_track(self):

        try:

            track = self.spotify.current_user_playing_track()

            if not track:
                return None

            item = track.get("item")

            if not item:
                return None

            artists = ", ".join(
                artist["name"]
                for artist in item.get("artists", [])
            )

            return {
                "id": item.get("id"),
                "title": item.get("name", ""),
                "artist": artists,
                "album": item.get("album", {}).get("name", ""),
                "duration": item.get("duration_ms", 0) / 1000,
                "progress_ms": track.get("progress_ms") or 0,
                "is_playing": track.get("is_playing", False)
            }

        except Exception as error:

            print(f"Error Spotify: {error}")
            raise
