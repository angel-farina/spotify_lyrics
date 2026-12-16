import os
from dotenv import load_dotenv

load_dotenv()

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

SPOTIFY_REDIRECT_URI = os.getenv(
    "SPOTIFY_REDIRECT_URI",
    "http://127.0.0.1:8888/callback"
)

SPOTIFY_SCOPE = "user-read-currently-playing"

POLL_INTERVAL = 2

APP_NAME = "Spotify Lyrics Overlay"
APP_VERSION = "1.0.0"
