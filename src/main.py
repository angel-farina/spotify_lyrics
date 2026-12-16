
import sys
import signal
import threading

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QThread, Signal, QObject, QTimer

from pynput import keyboard

from spotify_client import SpotifyClient
from lyrics_client import LyricsClient
from overlay import LyricsOverlay

from config import POLL_INTERVAL, APP_NAME


# ==========================================
# WORKER DE SPOTIFY
# ==========================================

class SpotifyWorker(QThread):

    lyrics_updated = Signal(str, str, object)
    playback_changed = Signal(bool)
    progress_changed = Signal(int, bool)
    track_duration_changed = Signal(int)
    status_changed = Signal(str)

    def __init__(self):

        super().__init__()

        self.stop_event = threading.Event()

        self.spotify = None
        self.lyrics = LyricsClient()

        self.last_track_id = None
        self.last_playing = None

    def run(self):

        try:

            self.spotify = SpotifyClient()

            self.status_changed.emit(
                "Conectado a Spotify"
            )

        except Exception as error:

            self.status_changed.emit(
                f"Error de autenticación: {error}"
            )

            return

        while not self.stop_event.is_set():

            try:

                track = self.spotify.get_current_track()

                # ----------------------------------
                # SIN REPRODUCCIÓN
                # ----------------------------------

                if not track:

                    if self.last_track_id is not None:

                        self.last_track_id = None
                        self.last_playing = None

                        self.lyrics_updated.emit(
                            "", "", {}
                        )

                        self.playback_changed.emit(False)

                    self.status_changed.emit(
                        "Esperando una canción..."
                    )

                else:

                    track_id = (
                        track["id"]
                        or f'{track["artist"]}-{track["title"]}'
                    )

                    playing = track["is_playing"]

                    # ----------------------------------
                    # POSICIÓN DE REPRODUCCIÓN
                    # ----------------------------------

                    self.progress_changed.emit(
                        track["progress_ms"],
                        playing
                    )
                    self.track_duration_changed.emit(
                        int(track["duration"] * 1000)
                    )

                    # ----------------------------------
                    # ESTADO PLAY / PAUSE
                    # ----------------------------------

                    if playing != self.last_playing:

                        self.last_playing = playing

                        self.playback_changed.emit(
                            playing
                        )

                    # ----------------------------------
                    # CAMBIO DE CANCIÓN
                    # ----------------------------------

                    if track_id != self.last_track_id:

                        self.last_track_id = track_id

                        self.status_changed.emit(
                            f'Buscando: {track["title"]}'
                        )

                        result = self.lyrics.get_lyrics(
                            title=track["title"],
                            artist=track["artist"],
                            album=track["album"],
                            duration=track["duration"]
                        )

                        self.lyrics_updated.emit(
                            track["title"],
                            track["artist"],
                            result
                        )

                        self.status_changed.emit(
                            "Letras actualizadas"
                        )

            except Exception as error:

                self.status_changed.emit(
                    f"Error Spotify: {error}"
                )

            # Espera interrumpible para poder cerrar
            self.stop_event.wait(POLL_INTERVAL)

    def stop(self):

        self.stop_event.set()


# ==========================================
# SEÑALES DE ATAJOS
# ==========================================

class HotkeySignals(QObject):

    next_page = Signal()
    previous_page = Signal()

    increase_font = Signal()
    decrease_font = Signal()

    increase_opacity = Signal()
    decrease_opacity = Signal()

    move_up = Signal()
    move_down = Signal()
    move_left = Signal()
    move_right = Signal()

    increase_width = Signal()
    decrease_width = Signal()


# ==========================================
# ATAJOS GLOBALES
# ==========================================

def start_hotkeys(signals):

    shortcuts = {

        "<ctrl>+<alt>+<right>":
            signals.next_page.emit,

        "<ctrl>+<alt>+<left>":
            signals.previous_page.emit,

        "<ctrl>+<alt>+<up>":
            signals.increase_font.emit,

        "<ctrl>+<alt>+<down>":
            signals.decrease_font.emit,

        "<ctrl>+<alt>+o":
            signals.increase_opacity.emit,

        "<ctrl>+<alt>+p":
            signals.decrease_opacity.emit,

        "<ctrl>+<alt>+w":
            signals.move_up.emit,

        "<ctrl>+<alt>+s":
            signals.move_down.emit,

        "<ctrl>+<alt>+a":
            signals.move_left.emit,

        "<ctrl>+<alt>+d":
            signals.move_right.emit,

        "<ctrl>+<alt>+q":
            signals.increase_width.emit,

        "<ctrl>+<alt>+e":
            signals.decrease_width.emit,
    }

    listener = keyboard.GlobalHotKeys(shortcuts)

    listener.start()

    return listener


# ==========================================
# APLICACIÓN PRINCIPAL
# ==========================================

def main():

    # ----------------------------------
    # INICIALIZACIÓN QT
    # ----------------------------------

    app = QApplication(sys.argv)

    app.setApplicationName(APP_NAME)

    # Permitir Ctrl+C desde terminal
    signal.signal(
        signal.SIGINT,
        signal.SIG_DFL
    )

    signal_timer = QTimer()

    signal_timer.timeout.connect(
        lambda: None
    )

    signal_timer.start(200)

    # ----------------------------------
    # CREAR OVERLAY
    # ----------------------------------

    overlay = LyricsOverlay()

    # ----------------------------------
    # CREAR WORKER
    # ----------------------------------

    worker = SpotifyWorker()

    # ----------------------------------
    # CREAR ATAJOS
    # ----------------------------------

    hotkeys = HotkeySignals()

    hotkey_listener = start_hotkeys(
        hotkeys
    )

    # ==================================
    # CONEXIONES SPOTIFY / OVERLAY
    # ==================================

    def update_lyrics(title, artist, lyrics_data):

        if not title:

            overlay.hide_overlay()
            return

        overlay.set_song(
            title,
            artist,
            lyrics_data
        )

        # Si Spotify está reproduciendo,
        # mostrar el overlay.
        if worker.last_playing:
            overlay.show_lyrics()

    worker.lyrics_updated.connect(
        update_lyrics
    )

    # ----------------------------------
    # POSICIÓN DE REPRODUCCIÓN
    # ----------------------------------

    worker.progress_changed.connect(
        overlay.set_playback_position
    )

    worker.track_duration_changed.connect(
        overlay.set_track_duration
    )

    # ----------------------------------
    # PAUSA / REPRODUCCIÓN
    # ----------------------------------

    def on_playback_changed(playing):

        if playing:

            overlay.show_lyrics()

        else:

            if overlay.settings.get(
                "hide_when_paused", True
            ):

                overlay.hide_overlay()

            else:

                # Mantener las letras visibles,
                # pero detener su sincronización.
                overlay.set_playback_position(
                    int(overlay.playback_position * 1000),
                    False
                )

    worker.playback_changed.connect(
        on_playback_changed
    )

    # ----------------------------------
    # ESTADO
    # ----------------------------------

    worker.status_changed.connect(
        print
    )

    # ==================================
    # CONEXIONES DE ATAJOS
    # ==================================

    hotkeys.next_page.connect(
        overlay.next_page
    )

    hotkeys.previous_page.connect(
        overlay.previous_page
    )

    hotkeys.increase_font.connect(
        lambda: overlay.change_font_size(1)
    )

    hotkeys.decrease_font.connect(
        lambda: overlay.change_font_size(-1)
    )

    hotkeys.increase_opacity.connect(
        lambda: overlay.change_opacity(0.05)
    )

    hotkeys.decrease_opacity.connect(
        lambda: overlay.change_opacity(-0.05)
    )

    hotkeys.move_up.connect(
        lambda: overlay.move_overlay(0, -20)
    )

    hotkeys.move_down.connect(
        lambda: overlay.move_overlay(0, 20)
    )

    hotkeys.move_left.connect(
        lambda: overlay.move_overlay(-20, 0)
    )

    hotkeys.move_right.connect(
        lambda: overlay.move_overlay(20, 0)
    )

    hotkeys.increase_width.connect(
        lambda: overlay.resize_overlay(50)
    )

    hotkeys.decrease_width.connect(
        lambda: overlay.resize_overlay(-50)
    )

    # ==================================
    # CIERRE ORDENADO
    # ==================================

    def shutdown():

        print(
            "\nCerrando Spotify Lyrics Overlay..."
        )

        worker.stop()

        hotkey_listener.stop()

        if worker.isRunning():

            worker.wait(5000)

        overlay.animation.stop()

        print(
            "Aplicación cerrada correctamente."
        )

    app.aboutToQuit.connect(
        shutdown
    )

    # ==================================
    # INICIAR
    # ==================================

    print("--------------------------------")
    print(" SPOTIFY LYRICS OVERLAY 2.1")
    print("--------------------------------")

    print("Sincronización de letras: ACTIVADA")
    print("Actualización Spotify: 2 segundos")
    print("Actualización visual: 100 ms")

    print("--------------------------------")
    print("ATAJOS")
    print("--------------------------------")

    print("CTRL + ALT + LEFT    Página anterior")
    print("CTRL + ALT + RIGHT   Página siguiente")

    print("CTRL + ALT + UP      Aumentar fuente")
    print("CTRL + ALT + DOWN    Reducir fuente")

    print("CTRL + ALT + O       Aumentar opacidad")
    print("CTRL + ALT + P       Reducir opacidad")

    print("CTRL + ALT + W       Mover arriba")
    print("CTRL + ALT + S       Mover abajo")
    print("CTRL + ALT + A       Mover izquierda")
    print("CTRL + ALT + D       Mover derecha")

    print("CTRL + ALT + Q       Aumentar ancho")
    print("CTRL + ALT + E       Reducir ancho")

    print("--------------------------------")
    print("Presioná CTRL+C para salir.")
    print("--------------------------------")

    worker.start()

    try:

        sys.exit(
            app.exec()
        )

    finally:

        if worker.isRunning():

            worker.stop()
            worker.wait(5000)

        hotkey_listener.stop()


if __name__ == "__main__":

    main()
